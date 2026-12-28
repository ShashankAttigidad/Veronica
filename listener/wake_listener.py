import numpy as np
import sounddevice as sd
import speech_recognition as sr

from config import STT_LANGUAGE
from utils.helpers import logger, matched_wake_word


class WakeListener:
    """Always-on microphone listener for wake phrases like 'hey Veronica' / 'hey Vero'."""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.sample_rate = 16000
        self.chunk_seconds = 0.1
        self.max_buffer_seconds = 8
        self.wake_check_seconds = 4
        self.silent_threshold = 0.006
        logger.info(
            "Wake listener initialized. Wake words: veronica, ronica, veronika, "
            "feronica, vero, veero (with optional hey/ok/hi)."
        )

    def _frames_to_audio(self, frames):
        if not frames:
            return None
        audio_data = np.concatenate(frames, axis=0).flatten()
        audio_int16 = (audio_data * 32767).astype(np.int16)
        return sr.AudioData(audio_int16.tobytes(), self.sample_rate, 2)

    def _last_frames(self, frames, seconds):
        needed = max(1, int(seconds / self.chunk_seconds))
        return frames[-needed:]

    def _capture_command(self, max_seconds=6, silence_limit=1.2):
        """Capture spoken command after wake word until silence or timeout."""
        frames = []
        speaking = False
        silent_for = 0.0

        def callback(indata, frames_count, time_info, status):
            frames.append(indata.copy())

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            callback=callback,
            dtype=np.float32,
        ):
            max_chunks = int(max_seconds / self.chunk_seconds)
            for _ in range(max_chunks):
                sd.sleep(100)
                if not frames:
                    continue

                recent = np.concatenate(frames[-3:], axis=0) if len(frames) >= 3 else frames[-1]
                amplitude = np.abs(recent).mean()

                if amplitude > self.silent_threshold:
                    speaking = True
                    silent_for = 0.0
                elif speaking:
                    silent_for += self.chunk_seconds
                    if silent_for >= silence_limit:
                        break

        return self._frames_to_audio(frames)

    def listen_for_wake_word(self):
        """Block until a wake phrase is heard. Returns (detected, command_audio)."""
        frames = []
        max_frames = max(1, int(self.max_buffer_seconds / self.chunk_seconds))

        def callback(indata, frames_count, time_info, status):
            frames.append(indata.copy())
            while len(frames) > max_frames:
                frames.pop(0)

        logger.info("Listening for wake word...")
        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            callback=callback,
            dtype=np.float32,
        ):
            check_count = 0
            while True:
                sd.sleep(100)
                check_count += 1

                # Check roughly every 0.5 seconds.
                if check_count % 5 != 0 or not frames:
                    continue

                audio = self._frames_to_audio(self._last_frames(frames, self.wake_check_seconds))
                if not audio:
                    continue

                try:
                    text = self.recognizer.recognize_google(audio, language=STT_LANGUAGE).lower()
                except sr.UnknownValueError:
                    continue
                except Exception as e:
                    logger.debug(f"Wake check skipped: {e}")
                    continue

                phrase = matched_wake_word(text)
                if phrase:
                    logger.info(f"Wake detected ('{phrase}') in: {text}")
                    frames.clear()
                    return True, self._capture_command()

        return False, None

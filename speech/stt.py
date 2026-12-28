import numpy as np
import sounddevice as sd
import speech_recognition as sr

from config import STT_LANGUAGE
from utils.helpers import logger, strip_wake_words


class STT:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.sample_rate = 16000

    def get_command(self) -> str:
        logger.info("Listening for command...")
        try:
            audio = self._record_audio(max_duration=15, silence_limit=2.5)
            if audio is None:
                logger.warning("No audio recorded")
                return ""
            text = self.recognizer.recognize_google(audio, language=STT_LANGUAGE)
            text = strip_wake_words(text).lower()
            logger.info(f"User said: {text}")
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            logger.warning("Could not understand audio.")
            return ""
        except Exception as e:
            logger.error(f"STT Error: {e}")
            return ""

    def _record_audio(self, max_duration=15, silence_limit=2.5):
        frames = []
        max_samples = self.sample_rate * max_duration
        silent_threshold = 0.006
        silent_count = 0.0
        samples_per_check = int(self.sample_rate * 0.1)
        speech_started = False

        def callback(indata, frame_count, time_info, status):
            frames.append(indata.copy())

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            callback=callback,
            dtype=np.float32,
        ):
            while True:
                sd.sleep(100)
                if not frames:
                    continue

                current_total = sum(len(f) for f in frames)
                if current_total >= max_samples:
                    logger.info("Max duration reached")
                    break

                if current_total >= samples_per_check:
                    recent = np.concatenate(frames[-3:], axis=0) if len(frames) >= 3 else frames[-1]
                    amplitude = np.abs(recent).mean()

                    if amplitude > silent_threshold:
                        speech_started = True
                        silent_count = 0.0
                    elif speech_started:
                        silent_count += 0.1
                        if silent_count >= silence_limit:
                            logger.info(f"Silence detected after {silent_count:.1f}s, stopping recording")
                            break

        if not frames:
            return None

        audio_data = np.concatenate(frames, axis=0).flatten()
        audio_int16 = (audio_data * 32767).astype(np.int16)
        logger.info(
            f"Recorded {len(audio_int16)} samples ({len(audio_int16) / self.sample_rate:.1f}s)"
        )
        return sr.AudioData(audio_int16.tobytes(), self.sample_rate, 2)

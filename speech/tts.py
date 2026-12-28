import pyttsx3
from utils.helpers import logger

class TTS:
    def __init__(self):
        self.engine = pyttsx3.init('sapi5')
        self.engine.setProperty('rate', 170)
        self.engine.setProperty('volume', 1.0)
        
        # Set female voice (Veronica's voice)
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower() or 'hazel' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
        else:
            # Fallback to second voice (usually female on Windows)
            if len(voices) > 1:
                self.engine.setProperty('voice', voices[1].id)

    def speak(self, text: str):
        if not text:
            return
        logger.info(f"Veronica says: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
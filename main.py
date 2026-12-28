import re
import sys
import urllib.parse
import webbrowser

import config
from listener.wake_listener import WakeListener
from speech.stt import STT
from speech.tts import TTS
from brain.llm import Brain
from actions.system_control import SystemControl
from actions.browser_control import BrowserControl
from actions.messaging import Messaging
from actions.veronica_actions import VeronicaActions
from utils.helpers import logger, internet_available, strip_wake_words


class Veronica:
    def __init__(self):
        self.listener = WakeListener()
        self.stt = STT()
        self.tts = TTS()
        self.brain = Brain()
        self.actions = VeronicaActions()

        # Action modules are created only when needed.
        self.sys_ctrl = None
        self.browser_ctrl = None
        self.messaging = None
        self._internet_warning_given = False

    def _lazy_load_actions(self):
        if self.sys_ctrl is None:
            self.sys_ctrl = SystemControl()
            self.browser_ctrl = BrowserControl()
            self.messaging = Messaging()

    def _speak_internet_warning(self):
        if not self._internet_warning_given:
            self.tts.speak(
                "I don't have an internet connection right now. "
                "Voice recognition and web actions need internet."
            )
            self._internet_warning_given = True

    @staticmethod
    def _needs_internet(intent):
        return intent in {
            "send_message",
            "search_browser",
            "wikipedia_search",
            "play_youtube",
        }

    @staticmethod
    def _is_cancel(text):
        cleaned = (text or "").strip().lower()
        if cleaned in {"cancel", "abort", "never mind", "forget it", "no", "stop"}:
            return True
        return bool(
            re.match(
                r"^(?:please\s+)?(?:cancel|abort|never\s+mind|forget\s+it)\b",
                cleaned,
            )
        )

    def _collect_message_details(self, intent_data):
        recipient = (intent_data.get("recipient") or "").strip()
        message = (intent_data.get("message") or "").strip()

        if not recipient:
            self.tts.speak("Who would you like to message?")
            answer = strip_wake_words(self.stt.get_command()).strip()
            if not answer or self._is_cancel(answer):
                return None, None
            recipient = answer

        if not message:
            self.tts.speak("What should I say?")
            answer = strip_wake_words(self.stt.get_command()).strip()
            if not answer or self._is_cancel(answer):
                return None, None
            message = answer

        return recipient, message

    def _handle_send_message(self, intent_data):
        recipient, message = self._collect_message_details(intent_data)
        if recipient is None:
            return "Message cancelled."

        platform = intent_data.get("platform", "whatsapp")
        label = (
            "WhatsApp Business"
            if platform == "whatsapp_business"
            else "WhatsApp"
        )
        confirmed = False

        if config.CONFIRM_BEFORE_SEND:
            self.tts.speak(
                f"Message for {recipient} on {label}: {message}. "
                "Say send to confirm, or cancel."
            )
            answer = strip_wake_words(self.stt.get_command()).lower()
            if self._is_cancel(answer):
                return "Message cancelled."
            confirmed = bool(re.search(r"\b(send|yes|confirm|go ahead)\b", answer))
            if not confirmed:
                return "Message not sent."

        if not config.AUTO_SEND_MESSAGES and not confirmed:
            return "Automatic sending is disabled in config."

        self.tts.speak(f"Sending {label} message to {recipient}.")
        return self.messaging.send(recipient, message, platform)

    def _handle_complex(self, command: str):
        """Parse intent and dispatch it to the right autonomous handler."""
        command = strip_wake_words(command or "").strip()
        if not command:
            return None

        try:
            self._lazy_load_actions()
            intent_data = self.brain.parse_intent(command)
            logger.info(f"Intent data: {intent_data}")
        except Exception as e:
            logger.error(f"Parse error: {e}")
            self.tts.speak("I had trouble understanding that")
            return None

        intent = intent_data.get("intent")

        if intent == "stop":
            if intent_data.get("mode") == "shutdown":
                self.tts.speak("Shutting down. Goodbye.")
                return "SHUTDOWN"
            self.tts.speak("Going back to sleep. Say hey Vero to wake me.")
            return "SLEEP"

        if self._needs_internet(intent) and not internet_available():
            self._speak_internet_warning()
            if intent == "send_message":
                return "I can't send messages without internet."
            return "I'm offline right now."

        handlers = {
            "get_time": self.actions.get_time,
            "get_date": self.actions.get_date,
            "wikipedia_search": self.actions.wikipedia_search,
            "get_joke": self.actions.get_joke,
            "play_youtube": self.actions.play_youtube,
            "conversational": self.actions.conversational,
        }

        try:
            if intent in handlers:
                response = handlers[intent](intent_data)
            elif intent == "open_app":
                response = self.sys_ctrl.open_app(intent_data)
            elif intent == "control_system":
                response = self.sys_ctrl.execute(intent_data)
            elif intent == "search_browser":
                response = self.browser_ctrl.search_and_open_top3(intent_data)
            elif intent == "send_message":
                response = self._handle_send_message(intent_data)
            else:
                response = f"Searching for {command}"
                webbrowser.open(
                    "https://www.google.com/search?q=" + urllib.parse.quote_plus(command)
                )
        except Exception as e:
            logger.error(f"Handler error: {e}")
            response = "Something went wrong. Please try again."

        return response

    def _get_command_from_audio(self, audio):
        try:
            text = self.stt.recognizer.recognize_google(audio, language=config.STT_LANGUAGE)
            text = strip_wake_words(text).lower()
            logger.info(f"Command from wake audio: {text}")
            return text
        except Exception as e:
            logger.error(f"STT error: {e}")
            return ""

    def _continuous_mode(self, initial_command):
        """Hands-free loop after wake word. No more wake words needed."""
        command = strip_wake_words(initial_command or "").lower().strip()

        while True:
            if command:
                result = self._handle_complex(command)
                if result == "SHUTDOWN":
                    return False
                if result == "SLEEP":
                    return True
                if result:
                    self.tts.speak(result)
                else:
                    self.tts.speak("I didn't catch that.")
            else:
                self.tts.speak("I didn't catch that.")

            self.tts.speak("Yes?")
            command = strip_wake_words(self.stt.get_command()).lower().strip()

    def _cleanup(self):
        logger.info("Cleaning up resources...")
        if self.browser_ctrl:
            try:
                self.browser_ctrl.cleanup()
            except Exception as e:
                logger.error(f"Browser cleanup error: {e}")
        if self.messaging:
            try:
                self.messaging.cleanup()
            except Exception as e:
                logger.error(f"Messaging cleanup error: {e}")

    def run(self):
        logger.info("Veronica is ready. Say hey Veronica or hey Vero to start.")
        self.tts.speak("I'm online. Say hey Veronica or hey Vero to start.")

        if not internet_available():
            self._speak_internet_warning()

        try:
            while True:
                detected, wake_audio = self.listener.listen_for_wake_word()
                if not detected:
                    continue

                self.tts.speak("I'm listening.")

                command = ""
                if wake_audio:
                    command = self._get_command_from_audio(wake_audio)
                if not command:
                    command = self.stt.get_command()

                command = strip_wake_words(command).lower().strip()
                if self._continuous_mode(command) is False:
                    break
        except KeyboardInterrupt:
            logger.info("Shutting down Veronica...")
        finally:
            self._cleanup()
            logger.info("Veronica shut down complete.")
            sys.exit(0)


if __name__ == "__main__":
    Veronica().run()

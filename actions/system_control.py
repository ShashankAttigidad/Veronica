import time
import pyautogui
from utils.helpers import logger

class SystemControl:
    def execute(self, intent_data: dict) -> str:
        action = intent_data.get("action")
        
        if action == "mute" or action == "unmute":
            pyautogui.press('volumemute')
            return "System muted" if action == "mute" else "System unmuted"
        elif action == "volume_up":
            pyautogui.press('volumeup')
            return "Volume increased"
        elif action == "volume_down":
            pyautogui.press('volumedown')
            return "Volume decreased"
        return "Unknown system action."

    def _launch_via_start_menu(self, app_name: str) -> str:
        """Launch app via Windows Start menu search (most reliable for UWP apps)."""
        logger.info(f"Launching '{app_name}' via Start menu")
        pyautogui.hotkey("win")
        time.sleep(1)
        pyautogui.typewrite(app_name, interval=0.05)
        time.sleep(2)
        pyautogui.press("enter")
        time.sleep(2)
        return f"Opening {app_name}"

    def open_app(self, intent_data: dict) -> str:
        app_name = intent_data.get("app_name", "")
        try:
            # Use Start menu launch for all apps (most reliable method)
            return self._launch_via_start_menu(app_name)
        except Exception as e:
            logger.error(f"Start menu launch failed: {e}")
            return f"Could not find or open {app_name}"
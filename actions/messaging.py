import os
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, WebDriverException

import config
from utils.helpers import logger, internet_available


SEARCH_BOX_SELECTORS = [
    (By.CSS_SELECTOR, "div[aria-label='Search input textbox']"),
    (By.CSS_SELECTOR, "div[role='textbox'][contenteditable='true']"),
    (By.CSS_SELECTOR, "div[contenteditable='true'][data-tab='3']"),
    (By.XPATH, "(//div[@contenteditable='true'])[1]"),
]

MESSAGE_BOX_SELECTORS = [
    (By.CSS_SELECTOR, "div[aria-label='Type a message']"),
    (By.CSS_SELECTOR, "footer div[contenteditable='true']"),
    (By.CSS_SELECTOR, "div[contenteditable='true'][data-tab='10']"),
    (By.XPATH, "(//div[@contenteditable='true'])[last()]"),
]

READY_SELECTORS = [
    (By.CSS_SELECTOR, "div[aria-label='Chat list']"),
    (By.CSS_SELECTOR, "div[role='textbox'][contenteditable='true']"),
    (By.CSS_SELECTOR, "div[contenteditable='true']"),
]


class Messaging:
    """Sends hands-free messages through WhatsApp Web or WhatsApp Business Web."""

    def __init__(self):
        self._drivers = {}

    @staticmethod
    def _normalize_platform(platform):
        if platform and any(
            marker in str(platform).lower()
            for marker in ("business", "whatsapp_business")
        ):
            return "whatsapp_business"
        return "whatsapp"

    @staticmethod
    def _platform_label(platform):
        return "WhatsApp Business" if platform == "whatsapp_business" else "WhatsApp"

    def _profile_dir(self, platform):
        profile_name = (
            config.WHATSAPP_BUSINESS_PROFILE_NAME
            if platform == "whatsapp_business"
            else config.WHATSAPP_PROFILE_NAME
        )
        path = os.path.join(config.CHROME_PROFILE_ROOT, profile_name)
        os.makedirs(path, exist_ok=True)
        return path

    def _get_driver(self, platform):
        if self._drivers.get(platform) is None:
            logger.info(f"Starting Chrome profile for {self._platform_label(platform)}...")
            options = Options()
            options.add_argument("--user-data-dir=" + self._profile_dir(platform))
            options.add_argument("--disable-gpu")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            self._drivers[platform] = webdriver.Chrome(options=options)
        return self._drivers[platform]

    def _wait_for_element(self, driver, selectors, timeout=15):
        def condition(d):
            for by, selector in selectors:
                try:
                    for element in d.find_elements(by, selector):
                        if element.is_displayed():
                            return element
                except Exception:
                    continue
            return False

        try:
            return WebDriverWait(driver, timeout).until(condition)
        except TimeoutException:
            return None

    def _open_whatsapp(self, platform):
        driver = self._get_driver(platform)
        url = (
            config.WHATSAPP_BUSINESS_WEB_URL
            if platform == "whatsapp_business"
            else config.WHATSAPP_WEB_URL
        )
        driver.get(url)

        try:
            WebDriverWait(driver, 30).until(
                lambda d: any(d.find_elements(by, selector) for by, selector in READY_SELECTORS)
            )
            logger.info(f"{self._platform_label(platform)} Web is ready.")
        except Exception:
            logger.warning(
                f"{self._platform_label(platform)} may need a QR scan. "
                "Scan once in the opened Chrome window, then Veronica will remember it."
            )
            time.sleep(15)
        return driver

    @staticmethod
    def _type_slowly(element, text):
        element.click()
        try:
            element.send_keys(Keys.CONTROL, "a")
        except Exception:
            try:
                element.clear()
            except Exception:
                pass
        for char in text:
            element.send_keys(char)
            time.sleep(0.02)

    def send(self, recipient: str, message: str, platform="whatsapp") -> str:
        recipient = (recipient or "").strip()
        message = (message or "").strip()
        platform = self._normalize_platform(platform)
        label = self._platform_label(platform)

        if not recipient:
            return "No recipient specified"
        if not message:
            return "No message specified"
        if not internet_available():
            return "No internet connection. I can't send WhatsApp messages right now."

        try:
            driver = self._open_whatsapp(platform)

            search_box = self._wait_for_element(driver, SEARCH_BOX_SELECTORS, timeout=20)
            if not search_box:
                raise RuntimeError("Could not find WhatsApp search box")

            logger.info(f"Selecting recipient '{recipient}' on {label}")
            self._type_slowly(search_box, recipient)
            time.sleep(2)
            search_box.send_keys(Keys.RETURN)
            time.sleep(2)

            message_box = self._wait_for_element(driver, MESSAGE_BOX_SELECTORS, timeout=15)
            if not message_box:
                raise RuntimeError("Could not find WhatsApp message box after opening chat")

            logger.info(f"Sending {label} message to '{recipient}': {message}")
            self._type_slowly(message_box, message)
            message_box.send_keys(Keys.RETURN)
            time.sleep(1)

            return f"Message sent to {recipient} on {label}"
        except TimeoutException:
            logger.error("WhatsApp timed out waiting for an element")
            self._cleanup_platform(platform)
            return "Failed to send message. WhatsApp did not respond in time."
        except WebDriverException as e:
            logger.error(f"WhatsApp driver error: {e}")
            self._cleanup_platform(platform)
            return "Failed to send message. Check Chrome and WhatsApp Web."
        except Exception as e:
            logger.error(f"WhatsApp send error: {e}")
            self._cleanup_platform(platform)
            return f"Failed to send message: {e}"

    def send_whatsapp(self, recipient: str, message: str) -> str:
        return self.send(recipient, message, "whatsapp")

    def send_whatsapp_business(self, recipient: str, message: str) -> str:
        return self.send(recipient, message, "whatsapp_business")

    def _cleanup_platform(self, platform):
        driver = self._drivers.get(platform)
        if driver:
            try:
                driver.quit()
            except Exception:
                pass
            self._drivers[platform] = None

    def cleanup(self):
        for platform in list(self._drivers):
            self._cleanup_platform(platform)

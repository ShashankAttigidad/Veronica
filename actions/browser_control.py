import webbrowser
import urllib.parse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

from utils.helpers import logger, internet_available


class BrowserControl:
    def __init__(self):
        self.driver = None

    def _get_driver(self):
        # Lazy load Chrome to save memory when not in use.
        if not self.driver:
            logger.info("Initializing Chrome Driver...")
            options = Options()
            options.add_argument("--headless=new")
            options.add_argument("--disable-gpu")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            self.driver = webdriver.Chrome(options=options)
        return self.driver

    def open_url(self, intent_data: dict) -> str:
        query = intent_data.get("query", "")
        url = query if query.startswith("http") else f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
        webbrowser.open(url)
        return "Opened in browser"

    def search_and_open_top3(self, intent_data: dict) -> str:
        query = intent_data.get("query", "")
        if not internet_available():
            return "No internet connection. I can't search the web right now."

        try:
            driver = self._get_driver()
            driver.get(f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}")

            results = driver.find_elements(By.CSS_SELECTOR, "div.g a")[:3]
            links = [result.get_attribute("href") for result in results if result.get_attribute("href")]
            for link in links:
                webbrowser.open(link)

            return f"Opened top {len(links)} results for {query}"
        except Exception as e:
            logger.error(f"Selenium search error: {e}")
            webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}")
            return "Fell back to standard Google search."

    def cleanup(self):
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

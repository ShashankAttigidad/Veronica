import logging
import time
import re
import urllib.request

import config

logger = logging.getLogger("Veronica")


def setup_logger():
    if not logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            handlers=[logging.StreamHandler()],
        )
    return logger


setup_logger()


def _build_wake_regex():
    words = "|".join(re.escape(word) for word in sorted(config.WAKE_WORDS, key=len, reverse=True))
    return re.compile(
        rf"\b(?:hey|hi|ok|okay|hello)?\s*(?:{words})\b[,]?\s*",
        re.IGNORECASE,
    )


_WAKE_REGEX = _build_wake_regex()


def strip_wake_words(text: str) -> str:
    """Remove wake words such as 'hey Veronica' or 'hey Vero' from a command."""
    if not text:
        return ""
    return _WAKE_REGEX.sub("", str(text)).strip()


def matched_wake_word(text: str):
    """Return the wake phrase found in text, or None."""
    if not text:
        return None
    match = _WAKE_REGEX.search(str(text))
    return match.group(0).strip() if match else None


def contains_wake_word(text: str) -> bool:
    return matched_wake_word(text) is not None


def internet_available(url=None, timeout=None, retries=None) -> bool:
    """Return True if the machine can reach the internet."""
    url = url or config.INTERNET_CHECK_URL
    timeout = timeout or config.INTERNET_CHECK_TIMEOUT
    retries = config.INTERNET_CHECK_RETRIES if retries is None else retries

    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return response.getcode() == 200
        except Exception:
            if attempt < retries:
                time.sleep(0.5)
    return False


def retry(max_attempts=2, delay=1):
    def decorator(func):
        from functools import wraps

        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Attempt {attempt + 1} failed: {e}")
                    if attempt == max_attempts - 1:
                        raise
                    time.sleep(delay)

        return wrapper

    return decorator

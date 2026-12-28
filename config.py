import os

# Wake words Veronica responds to. "Hey", "OK", "Hi" prefixes are handled automatically.
WAKE_WORDS = [
    "veronica",
    "veronika",
    "ronica",
    "feronica",
    "vero",
    "veero",
]

STT_LANGUAGE = "en-US"

# Autonomous messaging. Set CONFIRM_BEFORE_SEND to True if you want a spoken
# "send / cancel" confirmation before a message is actually sent.
AUTO_SEND_MESSAGES = True
CONFIRM_BEFORE_SEND = True

# Internet check used before online actions (STT, web search, WhatsApp).
INTERNET_CHECK_URL = "https://www.google.com"
INTERNET_CHECK_TIMEOUT = 3
INTERNET_CHECK_RETRIES = 2

# WhatsApp Web. Personal and Business use separate Chrome profiles so both
# accounts can stay logged in at the same time.
WHATSAPP_WEB_URL = "https://web.whatsapp.com"
WHATSAPP_BUSINESS_WEB_URL = "https://web.whatsapp.com"
CHROME_DRIVER_PATH = None  # Uses system PATH by default.

CHROME_PROFILE_ROOT = os.path.join(
    os.getenv("LOCALAPPDATA", os.getenv("TEMP", "")),
    "VeronicaChromeProfiles",
)
WHATSAPP_PROFILE_NAME = "whatsapp-personal"
WHATSAPP_BUSINESS_PROFILE_NAME = "whatsapp-business"

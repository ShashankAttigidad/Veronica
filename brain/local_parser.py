import re
import datetime

from utils.helpers import logger, strip_wake_words


class LocalParser:
    """Rule-based intent parser for Veronica. Works fully offline."""

    APP_ALIASES = {
        "whatsapp business": "WhatsApp Business",
        "business whatsapp": "WhatsApp Business",
        "whatsapp": "WhatsApp",
        "whats app": "WhatsApp",
        "chrome": "Google Chrome",
        "browser": "Google Chrome",
        "youtube": "YouTube",
        "spotify": "Spotify",
        "vscode": "Visual Studio Code",
        "vs code": "Visual Studio Code",
        "visual studio code": "Visual Studio Code",
        "notepad": "Notepad",
        "calculator": "Calculator",
        "settings": "Settings",
        "file explorer": "File Explorer",
        "explorer": "File Explorer",
        "mail": "Mail",
        "outlook": "Outlook",
        "teams": "Microsoft Teams",
        "discord": "Discord",
        "telegram": "Telegram",
        "slack": "Slack",
        "zoom": "Zoom",
        "camera": "Camera",
        "photos": "Photos",
        "terminal": "Windows Terminal",
        "powershell": "Windows PowerShell",
        "command prompt": "Command Prompt",
        "cmd": "Command Prompt",
        "paint": "Paint",
        "store": "Microsoft Store",
        "edge": "Microsoft Edge",
        "firefox": "Mozilla Firefox",
        "netflix": "Netflix",
        "minecraft": "Minecraft",
        "steam": "Steam",
        "vlc": "VLC media player",
        "word": "Microsoft Word",
        "excel": "Microsoft Excel",
        "powerpoint": "Microsoft PowerPoint",
        "power point": "Microsoft PowerPoint",
        "one note": "OneNote",
        "onenote": "OneNote",
    }

    VOLUME_PATTERNS = [
        (r"\b(volume|sound)\s*(up|higher|louder|increase)\b", "volume_up"),
        (r"\b(volume|sound)\s*(down|lower|quieter|decrease)\b", "volume_down"),
        (r"\b(mute|silence|shut\s*up|no\s*sound)\b", "mute"),
        (r"\b(unmute|un[\s-]?mute|sound\s*on|volume\s*on)\b", "unmute"),
    ]

    BUSINESS_MARKERS = (
        "whatsapp business",
        "business whatsapp",
        "whats app business",
        "wa business",
    )
    PERSONAL_MARKERS = (
        "normal whatsapp",
        "personal whatsapp",
        "regular whatsapp",
        "whatsapp",
        "whats app",
        "wa",
    )

    PLATFORM_TOKEN_PATTERN = (
        r"(?:whatsapp\s+business|business\s+whatsapp|whats\s*app\s+business|wa\s+business|"
        r"normal\s+whatsapp|personal\s+whatsapp|regular\s+whatsapp|whatsapp|whats\s*app|wa)"
    )
    PLATFORM_PATTERN = re.compile(
        rf"\b(?:on|via|using|through)\s+{PLATFORM_TOKEN_PATTERN}\b",
        re.IGNORECASE,
    )
    MESSAGE_SPLIT_PATTERN = re.compile(
        r"\b(?:saying|that|says|with\s+message|message\s+is|message:)\b",
        re.IGNORECASE,
    )
    MESSAGE_VERB_PATTERN = re.compile(
        r"\b(?:send|text|message|msg|sms)\b",
        re.IGNORECASE,
    )
    FILLER_PATTERN = re.compile(
        r"\b(?:a|an|the|to|on|via|using|through|for|please|pls|plz)\b",
        re.IGNORECASE,
    )

    @classmethod
    def parse(cls, text: str) -> dict:
        """Parse a spoken command into an intent dictionary."""
        text_lower = strip_wake_words(text or "").lower()
        text_lower = re.sub(r"[\s,]+", " ", text_lower).strip()
        logger.info(f"Local parsing: '{text_lower}'")

        result = cls._check_stop(text_lower)
        if result:
            return result

        result = cls._check_time(text_lower)
        if result:
            return result

        result = cls._check_conversational(text_lower)
        if result:
            return result

        result = cls._check_wikipedia(text_lower)
        if result:
            return result

        result = cls._check_joke(text_lower)
        if result:
            return result

        result = cls._check_play_youtube(text_lower)
        if result:
            return result

        result = cls._parse_messaging(text_lower)
        if result:
            return result

        result = cls._check_whatsapp(text_lower)
        if result:
            return result

        result = cls._check_volume(text_lower)
        if result:
            return result

        result = cls._check_browser(text_lower)
        if result:
            return result

        result = cls._check_open_app(text_lower)
        if result:
            return result

        return {
            "intent": "search_browser",
            "query": text_lower if text_lower else "unknown command",
        }

    @classmethod
    def _check_stop(cls, text: str):
        if re.search(r"\b(shutdown|terminate|exit|quit)\b", text):
            return {"intent": "stop", "mode": "shutdown"}
        if re.search(r"\b(stop|sleep|goodbye|bye)\b", text):
            return {"intent": "stop", "mode": "sleep"}
        return None

    @classmethod
    def _check_time(cls, text: str):
        if re.search(r"\b(time|current time|what time)\b", text):
            return {
                "intent": "get_time",
                "time": datetime.datetime.now().strftime("%H:%M"),
            }
        return None

    @classmethod
    def _check_wikipedia(cls, text: str):
        patterns = [
            r"(?:who\s+(?:the\s+heck\s+)?is|tell\s+me\s+about|what\s+is|search\s+for)\s+(.+)",
            r"(?:wikipedia|wiki)\s+(.+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return {"intent": "wikipedia_search", "query": match.group(1).strip()}
        return None

    @classmethod
    def _check_joke(cls, text: str):
        if re.search(r"\b(joke|funny|laugh|make me laugh)\b", text):
            return {"intent": "get_joke"}
        return None

    @classmethod
    def _check_play_youtube(cls, text: str):
        match = re.search(r"(?:play|play\s+song|play\s+music|play\s+on\s+youtube)\s+(.+)", text)
        if match:
            return {"intent": "play_youtube", "query": match.group(1).strip()}
        if re.search(r"\bplay\s+on\s+youtube\b", text):
            return {"intent": "play_youtube", "query": "music"}
        return None

    @classmethod
    def _check_conversational(cls, text: str):
        if re.search(r"\b(date|today|what.?s\s+the\s+date)\b", text):
            return {
                "intent": "get_date",
                "date": datetime.datetime.now().strftime("%A, %B %d, %Y"),
            }
        if re.search(r"\b(how\s+are\s+you|how.*doing|what.*up)\b", text):
            return {
                "intent": "conversational",
                "response": "I'm doing great, thanks for asking!",
            }
        return None

    @classmethod
    def _detect_platform(cls, text: str) -> str:
        lowered = text.lower()
        for marker in cls.BUSINESS_MARKERS:
            if marker in lowered:
                return "whatsapp_business"
        return "whatsapp"

    @classmethod
    def _clean_recipient(cls, value: str) -> str:
        value = cls.MESSAGE_VERB_PATTERN.sub(" ", value)
        value = re.sub(rf"\b{cls.PLATFORM_TOKEN_PATTERN}\b", " ", value, flags=re.IGNORECASE)
        value = cls.FILLER_PATTERN.sub(" ", value)
        value = re.sub(r"\s+", " ", value)
        return value.strip(" ,.;:-")

    @classmethod
    def _clean_message(cls, value: str) -> str:
        value = re.sub(r"\s+", " ", value or "")
        return value.strip(" ,.;:-")

    @classmethod
    def _parse_messaging(cls, text: str):
        """Parse WhatsApp personal/business messages without needing exact phrasing."""
        has_platform = any(marker in text for marker in cls.BUSINESS_MARKERS + cls.PERSONAL_MARKERS)
        if not cls.MESSAGE_VERB_PATTERN.search(text) and not has_platform:
            return None

        # "open whatsapp" is an app launch, not a message.
        if re.match(r"^(?:open|launch|start)\b", text) and not cls.MESSAGE_VERB_PATTERN.search(text):
            return None

        platform = cls._detect_platform(text)
        work = text

        split = cls.MESSAGE_SPLIT_PATTERN.search(work)
        if split:
            left = work[: split.start()]
            message = work[split.end() :]
        else:
            platform_match = cls.PLATFORM_PATTERN.search(work)
            if platform_match:
                left = work[: platform_match.start()]
                message = work[platform_match.end() :]
            else:
                left = work
                message = ""

        recipient = cls._clean_recipient(left)
        message = cls._clean_message(message)

        # Fallback: first word is the recipient, rest is the message.
        if recipient and not message:
            parts = recipient.split(maxsplit=1)
            if len(parts) == 2:
                recipient = parts[0]
                message = cls._clean_message(parts[1])

        if not recipient:
            return None

        logger.info(f"Message intent: platform={platform}, recipient='{recipient}', message='{message}'")
        return {
            "intent": "send_message",
            "platform": platform,
            "recipient": recipient,
            "message": message,
        }

    @classmethod
    def _check_whatsapp(cls, text: str):
        """Handle 'open WhatsApp / WhatsApp Business' without a message."""
        if not any(marker in text for marker in cls.BUSINESS_MARKERS + cls.PERSONAL_MARKERS):
            return None
        app_name = "WhatsApp Business" if cls._detect_platform(text) == "whatsapp_business" else "WhatsApp"
        return {"intent": "open_app", "app_name": app_name}

    @classmethod
    def _check_volume(cls, text: str):
        for pattern, action in cls.VOLUME_PATTERNS:
            if re.search(pattern, text):
                return {"intent": "control_system", "action": action}
        return None

    @classmethod
    def _check_browser(cls, text: str):
        search_patterns = [
            r"(?:search|google|look\s*up|find)\s+(?:on\s+)?(?:the\s+)?(?:web|browser|internet|google)\s+(.+)",
            r"(?:search|google|look\s*up|find)\s+(.+)",
            r"(?:open\s+)?(?:chrome|browser|edge|firefox)\s+(?:and\s+)?(?:search|google)\s+(.+)",
            r"(?:open\s+)?(?:chrome|browser|edge|firefox)\s+(.+)",
            r"search\s+(?:for\s+)?(.+)",
        ]
        for pattern in search_patterns:
            match = re.search(pattern, text)
            if match:
                return {"intent": "search_browser", "query": match.group(1).strip()}

        url_match = re.search(r"(https?://\S+|www\.\S+)", text)
        if url_match:
            return {"intent": "search_browser", "query": url_match.group(1)}
        return None

    @classmethod
    def _check_open_app(cls, text: str):
        match = re.search(r"(?:open|launch|start|run)\s+(.+)", text)
        if not match:
            return None
        app_name = match.group(1).strip()

        for alias, real_name in cls.APP_ALIASES.items():
            if alias in app_name:
                return {"intent": "open_app", "app_name": real_name}

        return {"intent": "open_app", "app_name": app_name.title()}

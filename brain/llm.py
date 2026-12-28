from brain.local_parser import LocalParser
from utils.helpers import logger

class Brain:
    def __init__(self):
        pass

    def parse_intent(self, text: str) -> dict:
        """Parse intent using local rule-based parser."""
        logger.info(f"Parsing command: '{text}'")
        intent = LocalParser.parse(text)
        logger.info(f"Parsed intent: {intent.get('intent')}")
        return intent

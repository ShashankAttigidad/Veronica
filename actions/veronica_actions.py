import pywhatkit
import wikipedia
import pyjokes
import datetime
from utils.helpers import logger

class VeronicaActions:
    """Handles Veronica-style actions: YouTube play, Wikipedia, jokes, time, date, conversational."""
    
    def play_youtube(self, intent_data: dict) -> str:
        """Play a song/query on YouTube."""
        query = intent_data.get("query", "")
        if not query:
            return "What would you like me to play?"
        try:
            logger.info(f"Playing on YouTube: {query}")
            pywhatkit.playonyt(query)
            return f"Playing {query} on YouTube"
        except Exception as e:
            logger.error(f"YouTube play error: {e}")
            return f"Failed to play {query} on YouTube"
    
    def get_time(self, intent_data: dict) -> str:
        """Get current time."""
        current_time = datetime.datetime.now().strftime('%H:%M')
        return f"Current time is {current_time}"
    
    def get_date(self, intent_data: dict) -> str:
        """Get current date."""
        current_date = datetime.datetime.now().strftime('%A, %B %d, %Y')
        return f"Today is {current_date}"
    
    def wikipedia_search(self, intent_data: dict) -> str:
        """Search Wikipedia for a person/topic."""
        query = intent_data.get("query", "")
        if not query:
            return "What would you like me to search?"
        try:
            logger.info(f"Wikipedia search: {query}")
            info = wikipedia.summary(query, sentences=2)
            return info
        except wikipedia.exceptions.DisambiguationError:
            return f"Found multiple results for {query}. Please be more specific."
        except wikipedia.exceptions.PageError:
            return f"Sorry, I couldn't find information about {query}."
        except Exception as e:
            logger.error(f"Wikipedia error: {e}")
            return f"Failed to search Wikipedia for {query}"
    
    def get_joke(self, intent_data: dict) -> str:
        """Get a random joke."""
        try:
            joke = pyjokes.get_joke()
            return joke
        except Exception as e:
            logger.error(f"Joke error: {e}")
            return "Why do programmers prefer dark mode? Because light attracts bugs!"
    
    def conversational(self, intent_data: dict) -> str:
        """Handle conversational responses."""
        return intent_data.get("response", "I'm not sure how to respond to that.")

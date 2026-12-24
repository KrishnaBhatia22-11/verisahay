"""The AI layer. It turns a masked message into labels, and nothing else.

app/core.py does not import this package. app/main.py connects the two if USE_AI is on. Without USE_AI and a key, no
file of the google-genai package is loaded and nothing can be sent.
"""

import logging

from app.ai.guard import Guard
from app.settings import Settings

logger = logging.getLogger("verisahay")


def connect(settings: Settings) -> Guard | None:
    """The reader with all its limits, or None. Then the app works with the rules alone."""
    if not settings.use_ai or not settings.gemini_api_key:
        return None
    try:
        from app.ai.gemini import GeminiReader  # loads google-genai, so only if it is needed

        reader = GeminiReader(settings.gemini_api_key, settings.gemini_model, settings.ai_time_limit)
    except Exception as error:
        logger.error("ai=off error=%s", type(error).__name__)
        return None
    return Guard(reader, settings.ai_time_limit, settings.ai_per_minute, settings.ai_per_day)

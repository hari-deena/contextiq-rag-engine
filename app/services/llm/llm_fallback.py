import logging

from langchain_groq import ChatGroq

from app.core.config import settings


logger = logging.getLogger(__name__)


def get_fallback_llm():
    """
    Fallback LLM if primary fails.
    """

    logger.warning(
        "Using fallback LLM"
    )

    return ChatGroq(

        groq_api_key=(
            settings.GROQ_API_KEY
        ),

        model_name=(
            settings.FALLBACK_GROQ_MODEL
        ),

        temperature=0,

        max_retries=2,

        timeout=60,
    )
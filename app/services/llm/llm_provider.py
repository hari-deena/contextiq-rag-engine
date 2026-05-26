# from langchain_groq import ChatGroq
# from app.core.config import settings

# _llm = None

# def get_llm():
#     global _llm

#     if _llm is None:
#         _llm = ChatGroq(
#             groq_api_key=settings.GROQ_API_KEY,
#             model_name="llama-3.3-70b-versatile",
#             temperature=0
#         )

#     return _llm



import logging

from functools import lru_cache

from app.services.llm.llm_factory import (
    LLMFactory
)


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_llm():
    """
    Cached LLM instance.
    One instance per worker.
    """

    logger.info(
        "Initializing LLM client"
    )

    return (
        LLMFactory
        .create_groq_llm()
    )


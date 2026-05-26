from langchain_groq import ChatGroq

from app.core.config import settings


class LLMFactory:
    """
    Factory for creating LLM clients.
    """

    @staticmethod
    def create_groq_llm():

        return ChatGroq(

            groq_api_key=(
                settings.GROQ_API_KEY
            ),

            model_name=(
                settings.GROQ_MODEL
            ),

            temperature=0,

            max_retries=3,

            timeout=60,
        )
# from langchain_openai import OpenAIEmbeddings

# from app.core.config import settings


# def get_embeddings():

#     embeddings = OpenAIEmbeddings(
#         model=settings.EMBEDDING_MODEL
#     )

#     return embeddings


# Singleton Pattern: Reuse the embedding instance.
# Retry Mechanism: Automatic retries with exponential backoff.
# Timeouts & Concurrency Control: Prevent hanging requests.
# Batching Configuration: Optimize throughput.
# Observability: Log initialization and errors.



# import logging
# from functools import lru_cache
# from langchain_openai import OpenAIEmbeddings
# from app.core.config import settings

# logger = logging.getLogger(__name__)

# class EmbeddingService:
#     """
#     Enterprise-grade embedding service with retry logic, 
#     caching, and configuration management.
#     """
    
#     _instance = None

#     @classmethod
#     def get_instance(cls) -> OpenAIEmbeddings:
#         """
#         Singleton pattern to ensure only one embedding client is created.
#         Uses lru_cache for thread-safe lazy initialization.
#         """
#         if cls._instance is None:
#             cls._instance = cls._create_embedding_client()
#         return cls._instance

#     @staticmethod
#     def _create_embedding_client() -> OpenAIEmbeddings:
#         """
#         Configures the OpenAI Embeddings client with production-grade parameters.
#         """
#         try:
#             logger.info(f"Initializing OpenAI Embeddings with model: {settings.EMBEDDING_MODEL}")
            
#             embeddings = OpenAIEmbeddings(
#                 model=settings.EMBEDDING_MODEL,
                
#                 # 🛡️ Reliability & Performance Parameters
#                 request_timeout=60,          # Timeout in seconds (prevent hanging)
#                 max_retries=3,               # Retry failed requests 3 times
#                 chunk_size=1000,             # Max documents per batch request
#                 show_progress_bar=False,     # Disable progress bar in production logs
                
#                 # ⚙️ Advanced Configuration
#                 dimensions=1536,             # Explicitly set dimensions (if supported by model)
#                 openai_api_key=settings.OPENAI_API_KEY,  # Explicit key injection
#                 openai_api_base=settings.OPENAI_BASE_URL if hasattr(settings, 'OPENAI_BASE_URL') else None,  # For Azure/Proxy
#             )
            
#             logger.info("OpenAI Embeddings client initialized successfully.")
#             return embeddings
        
#         except Exception as e:
#             logger.error(f"Failed to initialize OpenAI Embeddings: {str(e)}")
#             raise RuntimeError("Embedding service initialization failed") from e

# # Convenience function for backward compatibility
# def get_embeddings() -> OpenAIEmbeddings:
#     return EmbeddingService.get_instance()




# app/services/embedding/embedding_service.py (Advanced Version)

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from app.core.logger import logger



import logging
from langchain_openai import OpenAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls._create_with_fallback()
        return cls._instance

    @staticmethod
    def _create_with_fallback():
        """
        Try OpenAI first, fallback to HuggingFace if OpenAI fails.
        Uses CORRECT config fields for each provider.
        """
        # Try OpenAI Embeddings
        try:
            logger.info(f"Initializing OpenAI Embeddings: {settings.EMBEDDING_MODEL}")
            return OpenAIEmbeddings(
                model=settings.EMBEDDING_MODEL,  # ✅ Correct field
                request_timeout=settings.EMBEDDING_TIMEOUT,
                max_retries=3,
                chunk_size=settings.EMBEDDING_BATCH_SIZE,
                show_progress_bar=False,
            )
        except Exception as e:
            logger.warning(f"OpenAI Embeddings failed: {e}. Falling back to HuggingFace.")
        
        # Fallback to HuggingFace Embeddings
        try:
            logger.info(f"Initializing HuggingFace Embeddings: {settings.EMBEDDING_MODEL_HF}")
            return HuggingFaceEmbeddings(
                model_name=settings.EMBEDDING_MODEL_HF,  # ✅ Correct field (NOT MODEL_NAME!)
                model_kwargs={
                    'device': 'cpu',  # Use 'cuda' if GPU available
                    'trust_remote_code': True
                },
                encode_kwargs={
                    'normalize_embeddings': True,  # Important for cosine similarity
                    'batch_size': 32  # Adjust based on memory
                }
            )
        except Exception as fallback_err:
            logger.critical(f"All embedding providers failed: {fallback_err}")
            raise RuntimeError("No available embedding service - check configuration") from fallback_err

def get_embeddings():
    return EmbeddingService.get_instance()            
            
            
            
            
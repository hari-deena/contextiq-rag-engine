from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    # 🧠 Embedding Configuration — SEPARATE FROM LLM!
    EMBEDDING_MODEL: str = Field(default="text-embedding-3-small", env="EMBEDDING_MODEL")
    EMBEDDING_MODEL_HF: str = Field(default="BAAI/bge-small-en-v1.5", env="EMBEDDING_MODEL_HF")  # ← NEW!
    EMBEDDING_PROVIDER: str = Field(default="openai", env="EMBEDDING_PROVIDER")  # "openai" | "huggingface"
    
    UPLOAD_DIR: str

    CHROMA_PATH: str
    
    # Chunking Configuration (in Tokens, not characters)
    CHUNK_SIZE_TOKENS: int = 512
    CHUNK_OVERLAP_TOKENS: int = 50
    GROQ_API_KEY: str = Field(..., env="GROQ_API_KEY")
    
    
    # Embedding Configuration
    # OPENAI_API_KEY: str = Field(..., env="OPENAI_API_KEY")
    # OPENAI_BASE_URL: str | None = Field(None, env="OPENAI_BASE_URL")  # Optional for Azure/Local proxies
    
    # Performance Tuning
    EMBEDDING_BATCH_SIZE: int = 1000  # Match chunk_size in service
    EMBEDDING_TIMEOUT: int = 60       # Seconds
    
    GROQ_MODEL: str = Field(default="llama-3.3-70b-versatile", env="GROQ_MODEL")
    FALLBACK_GROQ_MODEL: str = Field(default="llama3-8b-8192", env="FALLBACK_GROQ_MODEL")

    class Config:
        env_file = ".env"


settings = Settings()




# from typing import Literal
# from pydantic import Field, model_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         extra="ignore"
#     )

#     EMBEDDING_PROVIDER: Literal["openai", "huggingface"] = "openai"

#     OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
#     HF_EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"

#     UPLOAD_DIR: str = "uploads"
#     CHROMA_PATH: str = "app/db/chroma_db"

#     CHUNK_SIZE_TOKENS: int = Field(default=500, gt=0)
#     CHUNK_OVERLAP_TOKENS: int = Field(default=50, ge=0)

#     EMBEDDING_BATCH_SIZE: int = Field(default=64, gt=0)
#     EMBEDDING_TIMEOUT: int = Field(default=60, gt=0)

#     GROQ_API_KEY: str

#     @model_validator(mode="after")
#     def validate_chunking(self):
#         if self.CHUNK_OVERLAP_TOKENS >= self.CHUNK_SIZE_TOKENS:
#             raise ValueError(
#                 "CHUNK_OVERLAP_TOKENS must be smaller than CHUNK_SIZE_TOKENS"
#             )
#         return self


# settings = Settings()



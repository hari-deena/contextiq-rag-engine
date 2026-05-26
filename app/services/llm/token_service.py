import tiktoken

from app.core.config import settings


def count_tokens(text: str):

    encoding = tiktoken.encoding_for_model(
        settings.MODEL_NAME
    )

    return len(encoding.encode(text))
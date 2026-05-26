import re

from functools import lru_cache

from rank_bm25 import BM25Okapi

from app.services.document.document_store import (
    load_all_documents
)


def tokenize(text: str):

    return re.findall(
        r"\w+",
        text.lower()
    )


@lru_cache(maxsize=1)
def get_bm25_index():
    """
    Cached BM25 index.
    """

    documents = load_all_documents()

    tokenized_docs = [

        tokenize(doc.page_content)

        for doc in documents
    ]

    bm25 = BM25Okapi(
        tokenized_docs
    )

    return bm25, documents
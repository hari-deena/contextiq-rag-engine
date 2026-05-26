from typing import List

from sentence_transformers import (
    CrossEncoder
)

from langchain_core.documents import (
    Document
)

# Singleton model
_reranker_model = None


def get_reranker():

    global _reranker_model

    if _reranker_model is None:

        _reranker_model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
        )

    return _reranker_model


def rerank_documents(
    query: str,
    documents: List[Document],
    top_k: int = 5
) -> List[Document]:
    """
    Cross-encoder reranking.
    """

    if not documents:
        return []

    model = get_reranker()

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    scores = model.predict(
        pairs
    )

    ranked = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        doc
        for doc, _ in ranked[:top_k]
    ]
    
    
    
def preload_reranker():
    """
    Preload reranker model during startup.
    """

    get_reranker()
    
    
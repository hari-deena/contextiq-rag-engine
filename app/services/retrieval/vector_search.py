from typing import List

from langchain_core.documents import (
    Document
)


def vector_search(
    db,
    query: str,
    k: int = 10
) -> List[Document]:
    """
    Dense semantic retrieval.
    """

    return db.similarity_search(
        query=query,
        k=k
    )
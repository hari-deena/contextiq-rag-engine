from app.services.retrieval.hybrid_search import (
    hybrid_search
)


def retrieve_context(
    db,
    question: str
):
    """
    Enterprise retrieval pipeline.
    """

    docs = hybrid_search(
        db=db,
        query=question,
        k=5
    )

    return docs
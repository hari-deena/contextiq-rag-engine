# from app.services.retrieval.bm25_index import (
#     get_bm25_index
# )

# from app.services.retrieval.bm25_index import (
#     tokenize
# )


# def bm25_search(
#     query: str,
#     k: int = 5
# ):
#     """
#     Cached BM25 retrieval.
#     """

#     bm25, documents = (
#         get_bm25_index()
#     )

#     scores = bm25.get_scores(
#         tokenize(query)
#     )

#     ranked = sorted(
#         zip(documents, scores),
#         key=lambda x: x[1],
#         reverse=True
#     )

#     return [
#         doc
#         for doc, _ in ranked[:k]
#     ]




from app.services.retrieval.bm25_index import (
    get_bm25_index,
    tokenize
)


def bm25_search(
    query: str,
    k: int = 5
):
    """
    Sparse keyword retrieval.
    """

    bm25, documents = (
        get_bm25_index()
    )

    scores = bm25.get_scores(
        tokenize(query)
    )

    ranked = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        doc
        for doc, _ in ranked[:k]
    ]
    
    
    
    
    
    
    
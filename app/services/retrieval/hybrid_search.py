# from typing import List

# from langchain_core.documents import (
#     Document
# )

# from app.services.retrieval.vector_search import (
#     vector_search
# )

# from app.services.retrieval.bm25_search import (
#     bm25_search
# )

# from app.services.retrieval.reranker import (
#     rerank_documents
# )


# def hybrid_search(
#     db,
#     query: str,
#     all_documents: List[Document],
#     k: int = 5
# ) -> List[Document]:
#     """
#     Enterprise hybrid retrieval.
#     """

#     # -----------------------------------
#     # Dense retrieval
#     # -----------------------------------

#     vector_docs = vector_search(
#         db=db,
#         query=query,
#         k=10
#     )

#     # -----------------------------------
#     # Sparse retrieval
#     # -----------------------------------

#     bm25_docs = bm25_search(
#         documents=all_documents,
#         query=query,
#         k=10
#     )

#     # -----------------------------------
#     # Merge + deduplicate
#     # -----------------------------------

#     merged = {}

#     for doc in (
#         vector_docs + bm25_docs
#     ):

#         key = (
#             doc.page_content.strip()
#         )

#         if key not in merged:

#             merged[key] = doc

#     combined_docs = list(
#         merged.values()
#     )

#     # -----------------------------------
#     # Reranking
#     # -----------------------------------

#     reranked_docs = rerank_documents(
#         query=query,
#         documents=combined_docs,
#         top_k=k
#     )

#     return reranked_docs







from app.services.retrieval.vector_search import (
    vector_search
)

from app.services.retrieval.bm25_search import (
    bm25_search
)

from app.services.retrieval.reranker import (
    rerank_documents
)


def hybrid_search(
    db,
    query: str,
    k: int = 5
):

    # -----------------------------------
    # Dense retrieval
    # -----------------------------------

    vector_docs = vector_search(
        db=db,
        query=query,
        k=10
    )

    # -----------------------------------
    # Sparse retrieval
    # -----------------------------------

    bm25_docs = bm25_search(
        query=query,
        k=10
    )

    # -----------------------------------
    # Merge
    # -----------------------------------

    merged = {}

    for doc in (
        vector_docs + bm25_docs
    ):

        key = doc.page_content

        if key not in merged:

            merged[key] = doc

    combined_docs = list(
        merged.values()
    )

    # -----------------------------------
    # Rerank
    # -----------------------------------

    return rerank_documents(
        query=query,
        documents=combined_docs,
        top_k=k
    )
    
    
    
    
    
    
    
    
    
    
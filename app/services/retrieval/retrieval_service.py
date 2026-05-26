# from app.services.retrieval.hybrid_search import (
#     hybrid_search
# )


# def retrieve_context(
#     db,
#     question: str,
#     all_documents
# ):
#     """
#     Enterprise retrieval pipeline.
#     """

#     docs = hybrid_search(
#         db=db,
#         query=question,
#         all_documents=all_documents,
#         k=5
#     )

#     return docs
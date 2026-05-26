from langchain_core.documents import (
    Document
)

from app.services.context.deduplication import (
    deduplicate_documents
)

from app.services.context.relevance_filter import (
    filter_relevant_documents
)

from app.services.context.compression import (
    compress_documents
)

from app.services.context.token_budget import (
    apply_token_budget
)


def build_context(
    documents: list[Document]
) -> str:
    """
    Enterprise context pipeline.
    """

    if not documents:

        return ""

    # -----------------------------------
    # Deduplicate
    # -----------------------------------

    documents = deduplicate_documents(
        documents
    )

    # -----------------------------------
    # Filter
    # -----------------------------------

    documents = filter_relevant_documents(
        documents
    )

    # -----------------------------------
    # Compress
    # -----------------------------------

    documents = compress_documents(
        documents
    )

    # -----------------------------------
    # Apply token budget
    # -----------------------------------

    documents = apply_token_budget(
        documents
    )

    # -----------------------------------
    # Build final context
    # -----------------------------------

    context = "\n\n".join(

        doc.page_content

        for doc in documents
    )

    return context
from langchain_core.documents import (
    Document
)


MIN_CONTENT_LENGTH = 40


def filter_relevant_documents(
    documents: list[Document]
) -> list[Document]:
    """
    Remove low-quality chunks.
    """

    filtered = []

    for doc in documents:

        content = (
            doc.page_content.strip()
        )

        if len(content) >= MIN_CONTENT_LENGTH:

            filtered.append(doc)

    return filtered
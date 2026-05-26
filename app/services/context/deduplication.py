from langchain_core.documents import (
    Document
)


def deduplicate_documents(
    documents: list[Document]
) -> list[Document]:
    """
    Remove duplicate chunks.
    """

    seen = set()

    unique_docs = []

    for doc in documents:

        content = (
            doc.page_content.strip()
        )

        if content not in seen:

            seen.add(content)

            unique_docs.append(doc)

    return unique_docs
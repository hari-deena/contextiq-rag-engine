from langchain_core.documents import (
    Document
)


MAX_CHARS_PER_CHUNK = 1200


def compress_documents(
    documents: list[Document]
) -> list[Document]:
    """
    Compress oversized chunks.
    """

    compressed = []

    for doc in documents:

        content = (
            doc.page_content.strip()
        )

        if len(content) > MAX_CHARS_PER_CHUNK:

            content = (
                content[
                    :MAX_CHARS_PER_CHUNK
                ] + "..."
            )

        compressed.append(

            Document(
                page_content=content,
                metadata=doc.metadata
            )
        )

    return compressed
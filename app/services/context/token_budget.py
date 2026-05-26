from langchain_core.documents import (
    Document
)


MAX_CONTEXT_CHARS = 12000


def apply_token_budget(
    documents: list[Document]
) -> list[Document]:
    """
    Limit total context size.
    """

    final_docs = []

    total_chars = 0

    for doc in documents:

        content = (
            doc.page_content
        )

        content_len = len(content)

        if (
            total_chars + content_len
            > MAX_CONTEXT_CHARS
        ):
            break

        final_docs.append(doc)

        total_chars += content_len

    return final_docs
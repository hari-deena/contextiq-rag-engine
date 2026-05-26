from langchain_core.documents import (
    Document
)

from app.services.vectordb.chroma_service import (
    get_vector_db
)


def load_all_documents() -> list[Document]:
    """
    Load all indexed documents
    from ChromaDB.
    """

    db = get_vector_db()

    data = db.get()

    documents = []

    texts = data.get(
        "documents",
        []
    )

    metadatas = data.get(
        "metadatas",
        []
    )

    for text, metadata in zip(
        texts,
        metadatas
    ):

        documents.append(

            Document(
                page_content=text,
                metadata=metadata or {}
            )
        )

    return documents
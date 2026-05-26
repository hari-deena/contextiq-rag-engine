# # from langchain_chroma import Chroma
# # from app.services.embedding.embedding_service import get_embeddings
# # from app.core.config import settings
# # from langchain_core.documents import Document
# # import uuid
# # from functools import lru_cache

# # # Fixes: Singleton pattern for DB connection (performance).

# # # def get_vector_db():
# # #     return Chroma(
# # #         persist_directory=settings.CHROMA_PATH,
# # #         embedding_function=get_embeddings()
# # #     )

# # @lru_cache(maxsize=1)
# # def get_vector_db():
# #     """
# #     Uses lru_cache to ensure only ONE instance of ChromaDB is created 
# #     per worker, saving memory and initialization time.
# #     """
# #     return Chroma(
# #         persist_directory=settings.CHROMA_PATH,
# #         embedding_function=get_embeddings()
# #     )

# # def add_documents_to_db(documents: list[Document]):
# #     """
# #     Adds documents with unique IDs to prevent duplicates and ensure traceability.
# #     """
# #     db = get_vector_db()
    
# #     # Assign unique IDs to each chunk
# #     ids = [str(uuid.uuid4()) for _ in documents]
    
# #     # Add to DB
# #     db.add_documents(documents, ids=ids)
# #     return len(documents)


# import hashlib
# from functools import lru_cache

# from langchain_chroma import Chroma
# from langchain_core.documents import Document

# from app.core.config import settings
# from app.services.embedding.embedding_service import (
#     get_embeddings
# )


# @lru_cache(maxsize=1)
# def get_vector_db():
#     """
#     Singleton ChromaDB instance.
#     One instance per worker process.
#     """

#     return Chroma(
#         persist_directory=settings.CHROMA_PATH,
#         embedding_function=get_embeddings()
#     )


# def generate_sha256(text: str) -> str:
#     """
#     Generate deterministic SHA256 hash.
#     """

#     return hashlib.sha256(
#         text.encode("utf-8")
#     ).hexdigest()


# def add_documents_to_db(
#     documents: list[Document]
# ) -> int:
#     """
#     Add documents with deduplication.

#     Uses SHA256 chunk hash as ID.
#     Prevents duplicate vectors.
#     """

#     if not documents:
#         return 0

#     db = get_vector_db()

#     unique_documents = []
#     unique_ids = []

#     for index, doc in enumerate(documents):

#         content = doc.page_content.strip()

#         if not content:
#             continue

#         # -----------------------------------
#         # Generate chunk hash
#         # -----------------------------------
#         chunk_hash = generate_sha256(content)

#         # -----------------------------------
#         # Add metadata
#         # -----------------------------------
#         doc.metadata["chunk_hash"] = chunk_hash
#         doc.metadata["chunk_index"] = index

#         # -----------------------------------
#         # Deduplicate in current batch
#         # -----------------------------------
#         if chunk_hash not in unique_ids:

#             unique_documents.append(doc)
#             unique_ids.append(chunk_hash)

#     # -----------------------------------
#     # Check existing IDs in Chroma
#     # -----------------------------------
#     existing = db.get(
#         ids=unique_ids,
#         include=[]
#     )

#     existing_ids = set(existing["ids"])

#     final_docs = []
#     final_ids = []

#     for doc, doc_id in zip(
#         unique_documents,
#         unique_ids
#     ):

#         if doc_id not in existing_ids:

#             final_docs.append(doc)
#             final_ids.append(doc_id)

#     # -----------------------------------
#     # Insert only new chunks
#     # -----------------------------------
#     if final_docs:

#         db.add_documents(
#             documents=final_docs,
#             ids=final_ids
#         )

#     return len(final_docs)







import hashlib
import logging
import time

from functools import lru_cache
from typing import List

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.config import settings
from app.services.embedding.embedding_service import (
    get_embeddings
)

logger = logging.getLogger(__name__)


# =========================================
# CONFIG
# =========================================

MAX_RETRIES = 3

RETRY_DELAY_SECONDS = 2


# =========================================
# HASHING
# =========================================

def normalize_text(text: str) -> str:
    """
    Normalize text before hashing.
    """

    return " ".join(
        text.lower().split()
    ).strip()


def generate_sha256(text: str) -> str:
    """
    Generate deterministic SHA256 hash.
    """

    normalized = normalize_text(text)

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()


# =========================================
# CHROMA INSTANCE
# =========================================

@lru_cache(maxsize=1)
def get_vector_db() -> Chroma:
    """
    Singleton Chroma instance.

    One instance per worker process.
    """

    logger.info(
        "Initializing ChromaDB connection"
    )

    return Chroma(
        persist_directory=settings.CHROMA_PATH,
        embedding_function=get_embeddings()
    )


def reset_vector_db_cache():
    """
    Reset cached Chroma instance.
    """

    logger.warning(
        "Resetting ChromaDB cache"
    )

    get_vector_db.cache_clear()


# =========================================
# HEALTH CHECK
# =========================================

def is_chroma_healthy(
    db: Chroma
) -> bool:
    """
    Verify ChromaDB health.
    """

    try:

        db.get(
            limit=1,
            include=[]
        )

        return True

    except Exception as e:

        logger.error(
            f"Chroma health check failed: {e}"
        )

        return False


# =========================================
# SAFE CONNECTION
# =========================================

def get_healthy_vector_db() -> Chroma:
    """
    Get healthy Chroma connection.

    Recreates instance if unhealthy.
    """

    db = get_vector_db()

    if is_chroma_healthy(db):

        return db

    logger.warning(
        "Chroma unhealthy. Reconnecting..."
    )

    reset_vector_db_cache()

    db = get_vector_db()

    if not is_chroma_healthy(db):

        raise RuntimeError(
            "Unable to establish healthy "
            "ChromaDB connection."
        )

    return db


# =========================================
# DOCUMENT INSERTION
# =========================================

def add_documents_to_db(
    documents: List[Document]
) -> int:
    """
    Add documents with:
    - deduplication
    - retry logic
    - health checks
    - reconnection strategy
    """

    if not documents:

        logger.warning(
            "No documents received for indexing"
        )

        return 0

    # -------------------------------------
    # Deduplicate batch
    # -------------------------------------

    unique_documents = []

    unique_ids = []

    for index, doc in enumerate(documents):

        content = doc.page_content.strip()

        if not content:
            continue

        chunk_hash = generate_sha256(
            content
        )

        doc.metadata["chunk_hash"] = (
            chunk_hash
        )

        doc.metadata["chunk_index"] = (
            index
        )

        if chunk_hash not in unique_ids:

            unique_documents.append(doc)

            unique_ids.append(chunk_hash)

    if not unique_documents:

        logger.warning(
            "All chunks removed after dedup"
        )

        return 0

    # -------------------------------------
    # Retry Loop
    # -------------------------------------

    for attempt in range(
        1,
        MAX_RETRIES + 1
    ):

        try:

            logger.info(
                f"Chroma insert attempt "
                f"{attempt}/{MAX_RETRIES}"
            )

            db = get_healthy_vector_db()

            # -----------------------------
            # Existing IDs
            # -----------------------------

            existing = db.get(
                ids=unique_ids,
                include=[]
            )

            existing_ids = set(
                existing["ids"]
            )

            final_docs = []

            final_ids = []

            for doc, doc_id in zip(
                unique_documents,
                unique_ids
            ):

                if doc_id not in existing_ids:

                    final_docs.append(doc)

                    final_ids.append(doc_id)

            # -----------------------------
            # Nothing new
            # -----------------------------

            if not final_docs:

                logger.info(
                    "No new chunks to insert"
                )

                return 0

            # -----------------------------
            # Insert
            # -----------------------------

            db.add_documents(
                documents=final_docs,
                ids=final_ids
            )

            logger.info(
                f"Inserted "
                f"{len(final_docs)} chunks"
            )

            return len(final_docs)

        except Exception as e:

            logger.exception(
                f"Chroma insert failed "
                f"(attempt {attempt}): {e}"
            )

            reset_vector_db_cache()

            if attempt == MAX_RETRIES:

                raise RuntimeError(
                    "Vector DB indexing failed."
                )

            time.sleep(
                RETRY_DELAY_SECONDS
            )

    return 0
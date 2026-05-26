# from langchain.text_splitter import (
#     RecursiveCharacterTextSplitter
# )


# def split_documents(documents):

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=50
#     )

#     chunks = splitter.split_documents(documents)

#     return chunks



# import logging
# from typing import List, Optional
# # from langchain.text_splitter import (
# #     RecursiveCharacterTextSplitter,
# #     TokenTextSplitter,
# #     MarkdownHeaderTextSplitter,
# #     Language
# # )
# from langchain_text_splitters import (
#     RecursiveCharacterTextSplitter,
#     TokenTextSplitter,
#     MarkdownHeaderTextSplitter,
#     Language
# )
# # from langchain_text_splitters import RecursiveCharacterTextSplitter, TokenTextSplitter
# from langchain_core.documents import Document
# from app.core.config import settings

# logger = logging.getLogger(__name__)

# class SplitterService:
#     """
#     Enterprise-grade document splitter supporting multiple strategies
#     and token-aware chunking.
#     """

#     @staticmethod
#     def split_documents(
#         documents: List[Document],
#         file_type: str = ".txt",
#         chunk_size: Optional[int] = None,
#         chunk_overlap: Optional[int] = None
#     ) -> List[Document]:
#         """
#         Main entry point for splitting documents.
        
#         Args:
#             documents: List of parsed/enriched documents.
#             file_type: Extension to determine strategy (.pdf, .md, .py, etc.).
#             chunk_size: Override default chunk size (in tokens).
#             chunk_overlap: Override default overlap (in tokens).
            
#         Returns:
#             List of chunked Documents with preserved metadata.
#         """
#         if not documents:
#             return []

#         # Use config defaults if not provided
#         chunk_size = chunk_size or settings.CHUNK_SIZE_TOKENS
#         chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP_TOKENS

#         logger.info(f"Splitting {len(documents)} docs with strategy for '{file_type}'")

#         try:
#             if file_type == ".md":
#                 chunks = SplitterService._split_markdown(documents, chunk_size, chunk_overlap)
#             elif file_type in [".py", ".js", ".java", ".cpp"]:
#                 chunks = SplitterService._split_code(documents, file_type, chunk_size, chunk_overlap)
#             else:
#                 # Default for PDF, TXT, DOCX
#                 chunks = SplitterService._split_general_text(documents, chunk_size, chunk_overlap)
        
#         except Exception as e:
#             logger.error(f"Splitting failed: {str(e)}. Falling back to basic splitter.")
#             # Fallback to basic recursive splitter
#             chunks = SplitterService._split_general_text(documents, chunk_size, chunk_overlap)

#         # Post-processing: Filter out empty or too-small chunks
#         valid_chunks = [
#             chunk for chunk in chunks 
#             if chunk.page_content.strip() and len(chunk.page_content) > 20
#         ]
        
#         logger.info(f"Generated {len(valid_chunks)} valid chunks from {len(documents)} documents")
#         return valid_chunks

#     @staticmethod
#     def _split_general_text(
#         documents: List[Document], 
#         chunk_size: int, 
#         chunk_overlap: int
#     ) -> List[Document]:
#         """
#         Uses TokenTextSplitter for accurate LLM context management.
#         """
#         splitter = TokenTextSplitter(
#             encoding_name="cl100k_base",  # Standard for GPT-3.5/4
#             chunk_size=chunk_size,
#             chunk_overlap=chunk_overlap
#         )
#         return splitter.split_documents(documents)

#     @staticmethod
#     def _split_markdown(
#         documents: List[Document], 
#         chunk_size: int, 
#         chunk_overlap: int
#     ) -> List[Document]:
#         """
#         Splits Markdown by headers first, then recursively by characters.
#         Preserves hierarchical structure.
#         """
#         headers_to_split_on = [
#             ("#", "Header 1"),
#             ("##", "Header 2"),
#             ("###", "Header 3"),
#         ]
        
#         markdown_splitter = MarkdownHeaderTextSplitter(
#             headers_to_split_on=headers_to_split_on
#         )
        
#         all_chunks = []
#         for doc in documents:
#             # Split by headers
#             header_chunks = markdown_splitter.split_text(doc.page_content)
            
#             # Further split large header chunks by tokens
#             token_splitter = TokenTextSplitter(
#                 encoding_name="cl100k_base",
#                 chunk_size=chunk_size,
#                 chunk_overlap=chunk_overlap
#             )
            
#             for h_chunk in header_chunks:
#                 # Merge header metadata into the chunk
#                 h_chunk.metadata.update(doc.metadata)
#                 sub_chunks = token_splitter.split_documents([h_chunk])
#                 all_chunks.extend(sub_chunks)
                
#         return all_chunks

#     @staticmethod
#     def _split_code(
#         documents: List[Document], 
#         file_type: str, 
#         chunk_size: int, 
#         chunk_overlap: int
#     ) -> List[Document]:
#         """
#         Uses language-aware splitting for code files.
#         """
#         # Map extension to LangChain Language enum
#         lang_map = {
#             ".py": Language.PYTHON,
#             ".js": Language.JS,
#             ".java": Language.JAVA,
#             ".cpp": Language.CPP,
#         }
        
#         language = lang_map.get(file_type, Language.PYTHON)
        
#         splitter = RecursiveCharacterTextSplitter.from_language(
#             language=language,
#             chunk_size=chunk_size,
#             chunk_overlap=chunk_overlap
#         )
        
#         return splitter.split_documents(documents)



import logging
from typing import List, Optional

from langchain_core.documents import Document

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    TokenTextSplitter,
    MarkdownHeaderTextSplitter,
    Language
)

from langchain_experimental.text_splitter import (
    SemanticChunker
)

from app.core.config import settings
from app.services.embedding.embedding_service import (
    get_embeddings
)

logger = logging.getLogger(__name__)


class SplitterService:
    """
    Enterprise-grade document splitter.

    Supports:
    - semantic chunking
    - markdown-aware chunking
    - code-aware chunking
    - token-aware chunking
    """

    @staticmethod
    def split_documents(
        documents: List[Document],
        file_type: str = ".txt",
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ) -> List[Document]:

        if not documents:
            return []

        chunk_size = (
            chunk_size
            or settings.CHUNK_SIZE_TOKENS
        )

        chunk_overlap = (
            chunk_overlap
            or settings.CHUNK_OVERLAP_TOKENS
        )

        logger.info(
            f"Splitting {len(documents)} docs "
            f"using strategy for '{file_type}'"
        )

        try:

            # -----------------------------------
            # Markdown strategy
            # -----------------------------------
            if file_type == ".md":

                chunks = (
                    SplitterService
                    ._split_markdown(
                        documents,
                        chunk_size,
                        chunk_overlap
                    )
                )

            # -----------------------------------
            # Code strategy
            # -----------------------------------
            elif file_type in [
                ".py",
                ".js",
                ".java",
                ".cpp"
            ]:

                chunks = (
                    SplitterService
                    ._split_code(
                        documents,
                        file_type,
                        chunk_size,
                        chunk_overlap
                    )
                )

            # -----------------------------------
            # Semantic strategy
            # Only for large docs
            # -----------------------------------
            elif SplitterService._should_use_semantic_chunking(
                documents
            ):

                logger.info(
                    "Using semantic chunking"
                )

                chunks = (
                    SplitterService
                    ._split_semantic(
                        documents
                    )
                )

            # -----------------------------------
            # Default strategy
            # -----------------------------------
            else:

                chunks = (
                    SplitterService
                    ._split_general_text(
                        documents,
                        chunk_size,
                        chunk_overlap
                    )
                )

        except Exception as e:

            logger.exception(
                f"Splitting failed: {str(e)}"
            )

            logger.warning(
                "Falling back to basic splitter"
            )

            chunks = (
                SplitterService
                ._split_general_text(
                    documents,
                    chunk_size,
                    chunk_overlap
                )
            )

        # -----------------------------------
        # Remove bad chunks
        # -----------------------------------
        valid_chunks = []

        for chunk in chunks:

            content = chunk.page_content.strip()

            if (
                content
                and len(content) > 20
            ):
                valid_chunks.append(chunk)

        logger.info(
            f"Generated {len(valid_chunks)} "
            f"valid chunks"
        )

        return valid_chunks

    # =======================================
    # SEMANTIC CHUNKING
    # =======================================

    @staticmethod
    def _split_semantic(
        documents: List[Document]
    ) -> List[Document]:
        """
        Semantic chunking for large documents.
        """

        chunker = SemanticChunker(
            embeddings=get_embeddings(),

            breakpoint_threshold_type="percentile",

            breakpoint_threshold_amount=90
        )

        all_chunks = []

        for doc in documents:

            try:

                semantic_docs = (
                    chunker.create_documents(
                        [doc.page_content]
                    )
                )

                # Preserve metadata
                for chunk in semantic_docs:

                    chunk.metadata.update(
                        doc.metadata
                    )

                    all_chunks.append(chunk)

            except Exception as e:

                logger.warning(
                    f"Semantic split failed: {e}"
                )

                all_chunks.append(doc)

        return all_chunks

    # =======================================
    # GENERAL TOKEN SPLITTER
    # =======================================

    @staticmethod
    def _split_general_text(
        documents: List[Document],
        chunk_size: int,
        chunk_overlap: int
    ) -> List[Document]:
        """
        Token-aware splitting.
        """

        splitter = TokenTextSplitter(
            encoding_name="cl100k_base",
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        return splitter.split_documents(
            documents
        )

    # =======================================
    # MARKDOWN SPLITTER
    # =======================================

    @staticmethod
    def _split_markdown(
        documents: List[Document],
        chunk_size: int,
        chunk_overlap: int
    ) -> List[Document]:
        """
        Markdown-aware splitting.
        """

        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ]

        markdown_splitter = (
            MarkdownHeaderTextSplitter(
                headers_to_split_on=headers_to_split_on
            )
        )

        token_splitter = TokenTextSplitter(
            encoding_name="cl100k_base",
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        all_chunks = []

        for doc in documents:

            header_chunks = (
                markdown_splitter.split_text(
                    doc.page_content
                )
            )

            for h_chunk in header_chunks:

                h_chunk.metadata.update(
                    doc.metadata
                )

                sub_chunks = (
                    token_splitter.split_documents(
                        [h_chunk]
                    )
                )

                all_chunks.extend(
                    sub_chunks
                )

        return all_chunks

    # =======================================
    # CODE SPLITTER
    # =======================================

    @staticmethod
    def _split_code(
        documents: List[Document],
        file_type: str,
        chunk_size: int,
        chunk_overlap: int
    ) -> List[Document]:
        """
        Language-aware code splitting.
        """

        lang_map = {
            ".py": Language.PYTHON,
            ".js": Language.JS,
            ".java": Language.JAVA,
            ".cpp": Language.CPP,
        }

        language = lang_map.get(
            file_type,
            Language.PYTHON
        )

        splitter = (
            RecursiveCharacterTextSplitter
            .from_language(
                language=language,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
        )

        return splitter.split_documents(
            documents
        )

    # =======================================
    # SEMANTIC CHUNK DECISION
    # =======================================

    @staticmethod
    def _should_use_semantic_chunking(
        documents: List[Document]
    ) -> bool:
        """
        Use semantic chunking only
        for large documents.
        """

        total_length = sum(
            len(doc.page_content)
            for doc in documents
        )

        return total_length > 5000
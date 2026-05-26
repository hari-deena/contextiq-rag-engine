from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from typing import List
from langchain_core.documents import Document
import logging

logger = logging.getLogger(__name__)

def load_document(file_path: str, file_extension: str) -> List[Document]:
    """
    Factory pattern for loading documents.
    """
    try:
        if file_extension == ".pdf":
            loader = PyPDFLoader(file_path)
        elif file_extension == ".txt":
            loader = TextLoader(file_path, encoding="utf-8")
        elif file_extension in [".md", ".markdown"]:
            loader = UnstructuredMarkdownLoader(file_path)
        else:
            raise ValueError(f"Unsupported file extension: {file_extension}")
        
        return loader.load()
    except Exception as e:
        logger.error(f"Failed to load document {file_path}: {str(e)}")
        raise RuntimeError(f"Document processing failed: {str(e)}")
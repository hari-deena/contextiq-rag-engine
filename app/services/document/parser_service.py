# app/services/document/parser_service.py

import logging
import re
from typing import List, Dict
from langchain_core.documents import Document
from unstructured.partition.text import partition_text
from app.services.security.sanitizer_service import SanitizerService



logger = logging.getLogger(__name__)

class ParserService:
    """
    Production-grade document parser for cleaning, structuring, 
    and enriching documents before chunking.
    """
    
    @staticmethod
    def parse_document(
        raw_documents: List[Document],
        file_metadata: Dict[str, str]
    ) -> List[Document]:
        """
        Main entry point: clean, structure, and enrich documents.
        
        Args:
            raw_documents: Output from loader_service
            file_type: File extension (e.g., ".pdf")
            file_metadata: Dict with filename, timestamp, etc.
            
        Returns:
            List of cleaned, structured, metadata-enriched Documents
        """
        parsed_docs = []
        
        for doc in raw_documents:
            # 1. Clean raw text
            cleaned_text = ParserService._clean_text(doc.page_content)
            if not cleaned_text.strip():
                continue  # Skip empty documents
            
            # 2. Extract structured elements (tables, sections, etc.)
            elements = ParserService._extract_elements(cleaned_text)
            
            # 3. Enrich each element with metadata
            for elem in elements:
                enriched = ParserService._add_metadata(
                    doc=elem,
                    file_metadata=file_metadata,
                    original_metadata=doc.metadata
                )
                parsed_docs.append(enriched)
        
        logger.info(
            f"Parsed {len(raw_documents)} raw docs → {len(parsed_docs)} structured docs"
        )
        return parsed_docs
    
    # @staticmethod
    # def _clean_text(text: str) -> str:
    #     """Remove noise: headers, footers, page numbers, artifacts"""
    #     if not text:
    #         return ""
        
    #     # Remove common PDF/text artifacts
    #     patterns = [
    #         r'Page\s*\d+\s*of\s*\d+',      # "Page 1 of 10"
    #         r'\n\s*\n\s*\n+',              # Triple+ newlines → double
    #         r'^\s*Header:.*$',             # Generic headers
    #         r'^\s*Footer:.*$',             # Generic footers
    #         r'[\x00-\x08\x0B\x0C\x0E-\x1F]', # Control characters
    #     ]
        
    #     cleaned = text
    #     for pattern in patterns:
    #         cleaned = re.sub(pattern, '', cleaned, flags=re.MULTILINE)
        
    #     return cleaned.strip()
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Safe text normalization only.
        """

        if not text:
            return ""

        # Remove control chars
        text = re.sub(
            r'[\x00-\x08\x0B\x0C\x0E-\x1F]',
            '',
            text
        )

        # Normalize whitespace
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # return text.strip()
        return SanitizerService.sanitize_text(text)
        
    
    @staticmethod
    def _extract_elements(text: str) -> List[Document]:

        try:
            elements = partition_text(text=text)

            docs = []

            for elem in elements:
                content = getattr(elem, "text", "").strip()

                if content:
                    docs.append(
                        Document(
                            page_content=content,
                            metadata={
                                "element_type": elem.category
                            }
                        )
                    )

            return docs

        except Exception as e:
            logger.warning(f"Parsing failed: {e}")

        return [
            Document(
                page_content=p.strip(),
                metadata={"element_type": "Paragraph"}
            )
            for p in text.split("\n\n")
            if p.strip()
        ]
        
    @staticmethod
    def _add_metadata(
        doc: Document,
        file_metadata: Dict[str, str],
        original_metadata: Dict[str, str]
    ) -> Document:
        """Merge file-level and element-level metadata"""
        doc.metadata.update({
            "source_filename": file_metadata.get("filename"),
            "file_extension": file_metadata.get("extension"),
            "upload_timestamp": file_metadata.get("timestamp"),
            "file_size": file_metadata.get("size"),
            **original_metadata  # Preserve loader metadata (page number, etc.)
        })
        return doc
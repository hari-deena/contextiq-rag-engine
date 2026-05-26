import logging
from typing import List

from langchain_core.documents import Document

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine


logger = logging.getLogger(__name__)


class PIIService:
    """
    Enterprise PII detection + masking service.
    """

    analyzer = AnalyzerEngine()

    anonymizer = AnonymizerEngine()

    @classmethod
    def mask_documents(
        cls,
        documents: List[Document]
    ) -> List[Document]:

        secured_docs = []

        for doc in documents:

            try:
                results = cls.analyzer.analyze(
                    text=doc.page_content,
                    language="en"
                )

                anonymized = cls.anonymizer.anonymize(
                    text=doc.page_content,
                    analyzer_results=results
                )

                secured_doc = Document(
                    page_content=anonymized.text,
                    metadata={
                        **doc.metadata,
                        "pii_masked": True,
                        "pii_entities": list({
                            result.entity_type
                            for result in results
                        })
                    }
                )

                secured_docs.append(secured_doc)

            except Exception as e:
                logger.exception(
                    f"PII masking failed: {str(e)}"
                )

                secured_docs.append(doc)

        return secured_docs
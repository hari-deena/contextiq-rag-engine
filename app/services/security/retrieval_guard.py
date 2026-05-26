# from typing import List

# from langchain_core.documents import Document

# from app.services.security.prompt_guard import (
#     PromptGuard
# )

# from app.services.security.sanitizer_service import (
#     SanitizerService
# )


# class RetrievalGuard:

#     @staticmethod
#     def secure_documents(
#         documents: List[Document]
#     ) -> List[Document]:

#         secured_docs = []

#         for doc in documents:

#             content = SanitizerService.sanitize_text(
#                 doc.page_content
#             )

#             if PromptGuard.detect_prompt_injection(
#                 content
#             ):
#                 content = PromptGuard.sanitize_prompt(
#                     content
#                 )

#             doc.page_content = content

#             secured_docs.append(doc)

#         return secured_docs



from typing import List

from langchain_core.documents import Document

from app.services.security.prompt_guard import (
    PromptGuard
)

from app.services.security.sanitizer_service import (
    SanitizerService
)


class RetrievalGuard:

    @staticmethod
    def secure_documents(
        documents: List[Document]
    ) -> List[Document]:

        secured_docs = []

        for doc in documents:

            content = SanitizerService.sanitize_text(
                doc.page_content
            )

            if PromptGuard.detect_prompt_injection(
                content
            ):
                content = PromptGuard.sanitize_prompt(
                    content
                )

            secured_docs.append(

                Document(
                    page_content=content,
                    metadata=doc.metadata
                )
            )

        return secured_docs

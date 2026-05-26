# from app.services.rag.retrieval_service import retrieve_context
# # from app.services.rag.context_builder import build_context
# from app.services.context.context_builder import build_context
# from app.services.llm.prompt_service import RAG_PROMPT
# from app.services.llm.llm_provider import get_llm
# from langchain_core.output_parsers import StrOutputParser
# from app.services.retrieval.query_rewriter import rewrite_query

# def generate_answer(db, question: str):
#     """
#     Generates an answer using RAG pipeline.
#     """
#     print(f"Generating answer for question: {question}")  # Debug log for question being processed
#     # 1. Retrieve
#     documents = retrieve_context(db=db, question=question)
#     print(f"Retrieved {len(documents)} documents for question: {question}")  # Debug log for retrieval results
#     # 2. Handle Empty Context (Prevent Hallucination)
#     # if not documents:
#     #     return {
#     #         "answer": "I could not find any relevant information in the database to answer this question.",
#     #         "documents": [],
#     #         "source_count": 0
#     #     }
    
#         # -----------------------------------
#     # FALLBACK RETRIEVAL
#     # -----------------------------------

#     if not documents:

#         rewritten_query = rewrite_query(
#             question
#         )

#         documents = retrieve_context(
#             db=db,
#             question=rewritten_query
#         )

#     # -----------------------------------
#     # FINAL FAILURE
#     # -----------------------------------

#     if not documents:

#         return {
#             "answer": (
#                 "I couldn't find enough "
#                 "relevant information "
#                 "to answer this question accurately. "
#                 "Try rephrasing the question "
#                 "or being more specific."
#             ),
#             "documents": [],
#             "source_count": 0
#         }
    
#     print(f"Building context for {len(documents)} documents")  # Debug log for context building
#     # 3. Build Context
#     context = build_context(documents)
#     print(f"Context built with length {len(context)} characters")  # Debug log for context length
#     # 4. Create Chain
#     llm = get_llm()
#     print(f"LLM initialized: {llm}")  # Debug log for LLM initialization
#     chain = RAG_PROMPT | llm | StrOutputParser()
    
#     print(f"Chain created successfully for question: {question}")  # Debug log for chain creation

#     # 5. Invoke
#     try:
#         response = chain.invoke({
#             "context": context,
#             "question": question
#         })
#     except Exception as e:
#         raise RuntimeError(f"LLM Generation failed: {str(e)}")

#     return {
#         "answer": response,
#         "documents": documents,
#         "source_count": len(documents)
#     }



# import logging

# from langchain_core.output_parsers import (
#     StrOutputParser
# )

# from app.services.rag.retrieval_service import (
#     retrieve_context
# )

# from app.services.context.context_builder import (
#     build_context
# )

# from app.services.llm.prompt_service import (
#     RAG_PROMPT
# )

# from app.services.llm.llm_provider import (
#     get_llm
# )

# from app.services.llm.llm_retry import (
#     invoke_with_retry
# )

# from app.services.llm.llm_monitoring import (
#     LLMMonitor
# )

# from app.services.retrieval.query_rewriter import (
#     rewrite_query
# )

# from app.services.security.output_guard import OutputGuard
# from app.services.security.prompt_guard import (
#     PromptGuard
# )

# from app.services.security.retrieval_guard import RetrievalGuard
# from app.services.security.sanitizer_service import (
#     SanitizerService
# )

# logger = logging.getLogger(__name__)


# def generate_answer(
#     db,
#     question: str
# ):
#     """
#     Enterprise RAG pipeline.

#     Flow:
#     Query
#     → Retrieval
#     → Query Rewrite Fallback
#     → Context Compression
#     → LLM Generation
#     """

#     logger.info(
#     "Generating RAG response"
# )
    
    
#     question = SanitizerService.sanitize_text(
#     question
#     )

#     if PromptGuard.detect_prompt_injection(
#         question
#     ):
#         # raise RuntimeError(
#         #     "Prompt injection detected."
#         # )
        
#         logger.warning(
#     "Potential prompt injection detected "
#     f"in query: {question}"
#         )

#         question = PromptGuard.sanitize_prompt(
#             question
#         )

#     # -----------------------------------
#     # 1. PRIMARY RETRIEVAL
#     # -----------------------------------

#     documents = retrieve_context(
#         db=db,
#         question=question
#     )

#     logger.info(
#         f"Primary retrieval "
#         f"returned {len(documents)} docs"
#     )
    
#     documents = RetrievalGuard.secure_documents(
#     documents
# )

#     # -----------------------------------
#     # 2. FALLBACK RETRIEVAL
#     # -----------------------------------

#     if not documents:

#         logger.warning(
#             "No documents found. "
#             "Trying rewritten query."
#         )

#         rewritten_query = rewrite_query(
#             question
#         )

#         logger.info(
#             f"Rewritten query: "
#             f"{rewritten_query}"
#         )

#         documents = retrieve_context(
#             db=db,
#             question=rewritten_query
#         )

#         logger.info(
#             f"Fallback retrieval "
#             f"returned {len(documents)} docs"
#         )

#     # -----------------------------------
#     # 3. FINAL FAILURE
#     # -----------------------------------

#     if not documents:

#         logger.warning(
#             "No relevant documents found "
#             "after fallback retrieval."
#         )

#         return {

#             "answer": (
#                 "I couldn't find enough "
#                 "relevant information "
#                 "to answer this question accurately. "
#                 "Try rephrasing the question "
#                 "or being more specific."
#             ),

#             "documents": [],

#             "source_count": 0
#         }

#     # -----------------------------------
#     # 4. CONTEXT BUILDING
#     # -----------------------------------

#     context = build_context(
#         documents
#     )

#     logger.info(
#         f"Context built "
#         f"with {len(context)} chars"
#     )

#     # -----------------------------------
#     # 5. INITIALIZE LLM
#     # -----------------------------------

#     llm = get_llm()

#     logger.info(
#         "LLM initialized successfully"
#     )

#     # -----------------------------------
#     # 6. CREATE CHAIN
#     # -----------------------------------

#     chain = (

#         RAG_PROMPT

#         | llm

#         | StrOutputParser()
#     )

#     logger.info(
#         "RAG chain created successfully"
#     )

#     # -----------------------------------
#     # 7. LLM EXECUTION
#     # -----------------------------------

#     start_time = (
#         LLMMonitor.start_timer()
#     )

#     try:

#         response = invoke_with_retry(

#             chain=chain,

#             payload={

#                 "context": context,

#                 "question": question
#             }
#         )
        
#         response = OutputGuard.sanitize_output(
#     response
# )

#         LLMMonitor.log_success(
#             start_time
#         )

#     except Exception as e:

#         LLMMonitor.log_failure(
#             start_time,
#             e
#         )

#         logger.exception(
#             "LLM generation failed"
#         )

#         raise RuntimeError(

#             f"LLM generation failed: "
#             f"{str(e)}"
#         )

#     # -----------------------------------
#     # 8. SUCCESS RESPONSE
#     # -----------------------------------

#     return {

#         "answer": response,

#         "documents": documents,

#         "source_count": len(documents)
#     }


import logging

from langchain_core.output_parsers import (
    StrOutputParser
)

from app.services.rag.retrieval_service import (
    retrieve_context
)

from app.services.context.context_builder import (
    build_context
)

from app.services.llm.prompt_service import (
    RAG_PROMPT
)

from app.services.llm.llm_provider import (
    get_llm
)

from app.services.llm.llm_retry import (
    invoke_with_retry
)

from app.services.llm.llm_monitoring import (
    LLMMonitor
)

from app.services.retrieval.query_rewriter import (
    rewrite_query
)

from app.services.security.prompt_guard import (
    PromptGuard
)

from app.services.security.retrieval_guard import (
    RetrievalGuard
)

from app.services.security.sanitizer_service import (
    SanitizerService
)

from app.services.security.output_guard import (
    OutputGuard
)

logger = logging.getLogger(__name__)


MAX_CONTEXT_CHARS = 12000


def generate_answer(
    db,
    question: str
):
    """
    Enterprise-grade RAG pipeline.

    Flow:
    Query
    → Query Sanitization
    → Prompt Protection
    → Retrieval
    → Retrieval Sanitization
    → Query Rewrite Fallback
    → Context Building
    → Context Limiting
    → LLM Generation
    → Output Protection
    """

    logger.info(
        "Generating RAG response"
    )

    # -----------------------------------
    # 1. SANITIZE QUERY
    # -----------------------------------

    question = SanitizerService.sanitize_text(
        question
    )

    # -----------------------------------
    # 2. PROMPT INJECTION PROTECTION
    # -----------------------------------

    if PromptGuard.detect_prompt_injection(
        question
    ):

        logger.warning(
            "Potential prompt injection detected"
        )

        question = PromptGuard.sanitize_prompt(
            question
        )

    # -----------------------------------
    # 3. PRIMARY RETRIEVAL
    # -----------------------------------

    documents = retrieve_context(
        db=db,
        question=question
    )

    logger.info(
        f"Primary retrieval returned "
        f"{len(documents)} docs"
    )

    # -----------------------------------
    # 4. RETRIEVAL SECURITY
    # -----------------------------------

    documents = RetrievalGuard.secure_documents(
        documents
    )

    # -----------------------------------
    # 5. FALLBACK RETRIEVAL
    # -----------------------------------

    if not documents:

        logger.warning(
            "No documents found. "
            "Trying rewritten query."
        )

        rewritten_query = rewrite_query(
            question
        )

        # -------------------------------
        # Sanitize rewritten query
        # -------------------------------

        rewritten_query = (
            SanitizerService.sanitize_text(
                rewritten_query
            )
        )

        rewritten_query = (
            PromptGuard.sanitize_prompt(
                rewritten_query
            )
        )

        logger.info(
            "Using rewritten query"
        )

        documents = retrieve_context(
            db=db,
            question=rewritten_query
        )

        logger.info(
            f"Fallback retrieval returned "
            f"{len(documents)} docs"
        )

        # -------------------------------
        # Secure fallback docs
        # -------------------------------

        documents = (
            RetrievalGuard.secure_documents(
                documents
            )
        )

    # -----------------------------------
    # 6. FINAL FAILURE
    # -----------------------------------

    if not documents:

        logger.warning(
            "No relevant documents found"
        )

        return {

            "answer": (
                "I couldn't find enough "
                "relevant information "
                "to answer this question accurately."
            ),

            "documents": [],

            "source_count": 0
        }

    # -----------------------------------
    # 7. CONTEXT BUILDING
    # -----------------------------------

    context = build_context(
        documents
    )

    # -----------------------------------
    # 8. CONTEXT LIMITING
    # -----------------------------------

    context = context[
        :MAX_CONTEXT_CHARS
    ]

    logger.info(
        f"Context built with "
        f"{len(context)} chars"
    )

    # -----------------------------------
    # 9. INITIALIZE LLM
    # -----------------------------------

    llm = get_llm()

    logger.info(
        "LLM initialized"
    )

    # -----------------------------------
    # 10. CREATE CHAIN
    # -----------------------------------

    chain = (

        RAG_PROMPT

        | llm

        | StrOutputParser()
    )

    logger.info(
        "RAG chain created"
    )

    # -----------------------------------
    # 11. LLM EXECUTION
    # -----------------------------------

    start_time = (
        LLMMonitor.start_timer()
    )

    try:

        response = invoke_with_retry(

            chain=chain,

            payload={

                "context": context,

                "question": question
            }
        )

        # -------------------------------
        # OUTPUT PROTECTION
        # -------------------------------

        response = (
            SanitizerService.sanitize_text(
                response
            )
        )

        response = (
            OutputGuard.sanitize_output(
                response
            )
        )

        LLMMonitor.log_success(
            start_time
        )

    except Exception as e:

        LLMMonitor.log_failure(
            start_time,
            e
        )

        logger.exception(
            "LLM generation failed"
        )

        raise RuntimeError(

            f"LLM generation failed: "
            f"{str(e)}"
        )

    # -----------------------------------
    # 12. SUCCESS RESPONSE
    # -----------------------------------

    return {

        "answer": response,

        "documents": documents,

        "source_count": len(documents)
    }
    
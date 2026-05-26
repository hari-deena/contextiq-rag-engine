import asyncio
import os
import logging
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.services.storage.file_storage import save_file
from app.services.document.loader_service import load_document
from app.services.document.parser_service import ParserService  # ← NEW IMPORT
from app.services.document.splitter_service import SplitterService
from app.services.vectordb.chroma_service import add_documents_to_db
from app.utils.validation   import validate_upload_file
from app.services.security.prompt_guard import PromptGuard
from app.services.security.pii_service import PIIService

router = APIRouter()
logger = logging.getLogger(__name__)

# Thread pool for CPU-bound tasks (loading/parsing/splitting/embedding)
executor = ThreadPoolExecutor(max_workers=4)

# @router.post("/upload", status_code=201)
# async def upload_document(file: UploadFile = File(...)):
#     """
#     Uploads a document, processes it (load → parse → split), 
#     and indexes it in Vector DB.
#     Uses thread pooling to avoid blocking the async event loop.
#     """
    
#     # 1. Validate File Type Early
#     # allowed_extensions = [".pdf", ".txt", ".md"]
#     # file_ext = os.path.splitext(file.filename)[1].lower()
#     # if file_ext not in allowed_extensions:
#     #     raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed.")
    
#     validated_file = await validate_upload_file(file)

#     try:
#         file_path = await save_file(file)

#         file_metadata = {
#             "filename": validated_file["filename"],
#             "extension": validated_file["extension"],
#             "mime_type": validated_file["mime_type"],
#             "timestamp": datetime.now().isoformat(),
#             "size": validated_file["size"],
#         }

#         logger.info(f"File saved to: {file_path}")

#         # 3. Process Document (CPU Bound - Offload to thread)
#         def process_and_index():
#             """
#             Synchronous pipeline: Load → Parse → Split → Index
#             Runs in thread pool to avoid blocking event loop.
#             """
#             # Load raw documents
#             raw_docs = load_document(file_path, file_ext)
#             logger.debug(f"Loaded {len(raw_docs)} raw documents")
            
#             # 🎯 PARSE: Clean, structure, and enrich documents
#             parsed_docs = ParserService.parse_document(
#                 raw_documents=raw_docs,
#                 file_metadata=file_metadata  # ← Pass metadata for tracing
#             )
#             logger.debug(f"Parsed into {len(parsed_docs)} structured documents")
            
#             # Split into chunks
#             # 🎯 Split with strategy awareness
#             chunks = SplitterService.split_documents(
#                 documents=parsed_docs,
#                 file_type=file_ext
#             )
            
#             # Add to Vector DB
#             count = add_documents_to_db(chunks)
#             logger.debug(f"Added {count} chunks to vector DB")
            
#             return {
#                 "raw_count": len(raw_docs),
#                 "parsed_count": len(parsed_docs),
#                 "chunk_count": len(chunks),
#                 "indexed_count": count
#             }

#         # Run CPU-heavy tasks in a separate thread
#         result = await asyncio.get_event_loop().run_in_executor(
#             executor, 
#             process_and_index
#         )

#         return {
#             "status": "success",
#             "message": "Document processed and indexed successfully.",
#             "filename": file.filename,
#             "processing_details": {
#                 "raw_documents": result["raw_count"],
#                 "parsed_documents": result["parsed_count"],
#                 "chunks_created": result["chunk_count"],
#                 "chunks_indexed": result["indexed_count"]
#             }
#         }

#     except ValueError as e:
#         logger.warning(f"Validation error: {str(e)}")
#         raise HTTPException(status_code=400, detail=str(e))
    
#     except RuntimeError as e:
#         # Catch errors from parser/loader services
#         logger.error(f"Processing error: {str(e)}")
#         raise HTTPException(status_code=422, detail=f"Document processing failed: {str(e)}")
    
#     except Exception as e:
#         logger.exception("Unexpected error during upload")
#         raise HTTPException(status_code=500, detail="Internal server error during processing.")
    
  
@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process document:
    Load -> Parse -> Split -> Index
    """

    try:
        # -----------------------------------
        # 1. Validate upload
        # -----------------------------------
        validated_file = await validate_upload_file(file)

        # -----------------------------------
        # 2. Save file
        # -----------------------------------
        file_path = await save_file(file)

        file_metadata = {
            "filename": validated_file["filename"],
            "extension": validated_file["extension"],
            "mime_type": validated_file["mime_type"],
            "timestamp": datetime.now().isoformat(),
            "size": validated_file["size"],
        }

        logger.info(f"File saved: {file_path}")

        # -----------------------------------
        # 3. CPU-heavy processing
        # -----------------------------------
        def process_and_index():
            """
            Synchronous document pipeline.
            Runs in thread pool.
            """

            # Load
            raw_docs = load_document(
                file_path=file_path,
                file_extension=validated_file["extension"]
            )

            logger.info(
                f"Loaded {len(raw_docs)} raw documents"
            )

            # Parse
            parsed_docs = ParserService.parse_document(
                raw_documents=raw_docs,
                file_metadata=file_metadata
            )

            logger.info(
                f"Parsed {len(parsed_docs)} documents"
            )
            
            
            # Prompt Injection Guard
            safe_docs = []
            for doc in parsed_docs:

                if PromptGuard.detect_prompt_injection(
                    doc.page_content
                ):
                    doc.page_content = PromptGuard.sanitize_prompt(
                        doc.page_content
                    )

                safe_docs.append(doc)
            
            # PII Masking
            secured_docs = PIIService.mask_documents(
                safe_docs
            )

            # Split
            # chunks = SplitterService.split_documents(
            #     documents=parsed_docs,
            #     file_type=validated_file["extension"]
            # )
            
            chunks = SplitterService.split_documents(
                documents=secured_docs,
                file_type=validated_file["extension"]
            )

            logger.info(
                f"Generated {len(chunks)} chunks"
            )

            # Index
            indexed_count = add_documents_to_db(chunks)

            logger.info(
                f"Indexed {indexed_count} chunks"
            )

            return {
                "raw_count": len(raw_docs),
                "parsed_count": len(parsed_docs),
                "chunk_count": len(chunks),
                "indexed_count": indexed_count,
            }

        # -----------------------------------
        # 4. Run in thread pool
        # -----------------------------------
        loop = asyncio.get_running_loop()

        result = await loop.run_in_executor(
            executor,
            process_and_index
        )

        # -----------------------------------
        # 5. Success response
        # -----------------------------------
        return {
            "status": "success",
            "message": "Document processed successfully.",
            "data": {
                "filename": validated_file["filename"],
                "mime_type": validated_file["mime_type"],
                "size": validated_file["size"],
                "processing_details": {
                    "raw_documents": result["raw_count"],
                    "parsed_documents": result["parsed_count"],
                    "chunks_created": result["chunk_count"],
                    "chunks_indexed": result["indexed_count"],
                }
            }
        }

    except HTTPException:
        raise

    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except RuntimeError as e:
        logger.error(f"Processing error: {str(e)}")

        raise HTTPException(
            status_code=422,
            detail=f"Document processing failed: {str(e)}"
        )

    except Exception:
        logger.exception("Unexpected upload failure")

        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )  
    
    
    
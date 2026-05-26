import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.api.api_router import api_router
from app.core.cors import setup_cors
from app.core.logger import logger
from app.services.embedding.embedding_service import  get_embeddings
from app.services.retrieval.reranker import preload_reranker
from starlette.middleware.cors import CORSMiddleware


app = FastAPI(
    title="PDF RAG API",
    description="Upload PDFs (memory only) → Ask questions. Powered by FAISS + OpenAI.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"], 
)



app.include_router(api_router, prefix="/api/v1")







# -----------------------------------
# Setup middlewares
# -----------------------------------

setup_cors(app)

@app.on_event("startup")
async def startup():

    logger.info(
        "Preloading embedding model..."
    )

    get_embeddings()
    
    
    logger.info(
        "Preloading reranker model..."
    )

    preload_reranker()
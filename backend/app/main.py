from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import logging

from app.config import UPLOAD_DIR, INDEX_DIR
from app.database.connection import init_db, AsyncSessionLocal
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.faiss_retriever import FAISSRetriever
from app.retrieval.sql_filter import SQLFilter
from app.llm.generator import LLMGenerator

from app.api import documents, query, analytics, feedback

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(INDEX_DIR, exist_ok=True)
    
    logger.info("Initializing database...")
    await init_db()
    
    logger.info("Initializing Singletons...")
    app.state.bm25_retriever = BM25Retriever()
    app.state.faiss_retriever = FAISSRetriever()
    app.state.sql_filter = SQLFilter()
    app.state.llm_generator = LLMGenerator()
    
    async with AsyncSessionLocal() as session:
        logger.info("Building BM25 Index...")
        await app.state.bm25_retriever.build_index(session)
        logger.info("Building FAISS Index...")
        await app.state.faiss_retriever.build_index(session)
        
    logger.info("Startup complete.")
    yield
    logger.info("Shutting down.")

app = FastAPI(
    title='SQL-Driven Document Intelligence System',
    description='System that integrates SQL metadata filtering with Hybrid Search.',
    version='1.0.0',
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://localhost:3000'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(query.router)
app.include_router(analytics.router)
app.include_router(feedback.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/")
async def root():
    return {"message": "SQL-Driven Document Intelligence System API is running."}

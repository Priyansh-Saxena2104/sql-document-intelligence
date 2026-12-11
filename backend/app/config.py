from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = 'postgresql+asyncpg://postgres:postgres@localhost:5432/document_intelligence'
    SYNC_DATABASE_URL: str = 'postgresql+psycopg2://postgres:postgres@localhost:5432/document_intelligence'
    OPENAI_API_KEY: str = ''
    OPENAI_MODEL: str = 'gpt-4o-mini'
    OPENAI_BASE_URL: str = 'https://api.openai.com/v1'
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    BM25_TOP_K: int = 20
    FAISS_TOP_K: int = 5
    FAISS_CANDIDATE_POOL: int = 50
    FINAL_TOP_K: int = 5
    RRF_K: int = 60
    EMBEDDING_MODEL: str = 'all-MiniLM-L6-v2'
    UPLOAD_DIR: str = 'data/documents'
    INDEX_DIR: str = 'data/indexes'
    MAX_FILE_SIZE_MB: int = 50

    class Config:
        env_file = '.env'

settings = Settings()

# Convenience exports for direct imports
UPLOAD_DIR = settings.UPLOAD_DIR
INDEX_DIR = settings.INDEX_DIR
MAX_FILE_SIZE_MB = settings.MAX_FILE_SIZE_MB
BM25_TOP_K = settings.BM25_TOP_K
FAISS_TOP_K = settings.FAISS_TOP_K
FAISS_CANDIDATE_POOL = settings.FAISS_CANDIDATE_POOL
FINAL_TOP_K = settings.FINAL_TOP_K
RRF_K = settings.RRF_K

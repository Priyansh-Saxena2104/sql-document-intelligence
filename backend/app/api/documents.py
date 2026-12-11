from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from typing import List, Optional
import os
from datetime import date
from pydantic import BaseModel, ConfigDict
from app.database.connection import get_db
from app.database.models import Document, DocumentChunk
from app.ingestion.pipeline import ingest_document
from app.config import UPLOAD_DIR, MAX_FILE_SIZE_MB

router = APIRouter(prefix='/documents', tags=['Documents'])

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    document_id: str
    title: str
    document_type: str
    department: str
    author: str
    publication_date: date
    access_level: str
    version: str
    file_path: str

class DocumentChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    chunk_id: str
    chunk_index: int
    content: str
    page_number: Optional[int]
    section: Optional[str]

class DocumentDetailResponse(DocumentResponse):
    chunks: List[DocumentChunkResponse]

class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(...),
    document_type: str = Form("policy"),
    department: Optional[str] = Form(""),
    author: Optional[str] = Form(""),
    publication_date: Optional[date] = Form(None),
    access_level: str = Form("public"),
    version: str = Form("1.0"),
    tags: str = Form(""),
    session: AsyncSession = Depends(get_db)
):
    if not file.filename.lower().endswith(('.pdf', '.txt', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: .pdf, .txt, .docx")
    
    content = await file.read()
    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File too large. Max size is {MAX_FILE_SIZE_MB}MB")
    
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, 'wb') as f:
        f.write(content)
        
    tag_list = [t.strip() for t in tags.split(',') if t.strip()] if tags else []
    pub_date = publication_date or date.today()
    
    result = await ingest_document(
        session=session,
        file_path=file_path,
        title=title,
        document_type=document_type,
        department=department or "General",
        author=author or "Unknown",
        publication_date=pub_date,
        access_level=access_level,
        version=version or "1.0",
        tags=tag_list
    )
    
    # Rebuild retrieval indexes so the new document is immediately searchable
    if hasattr(request.app.state, 'bm25_retriever'):
        await request.app.state.bm25_retriever.build_index(session)
    if hasattr(request.app.state, 'faiss_retriever'):
        await request.app.state.faiss_retriever.build_index(session)
        
    doc = await session.get(Document, result["document_id"])
    doc.document_id = str(doc.document_id)
    return doc

@router.get("", response_model=DocumentListResponse)
@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    department: Optional[str] = None,
    document_type: Optional[str] = None,
    access_level: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    session: AsyncSession = Depends(get_db)
):
    query = select(Document)
    if department:
        query = query.filter(Document.department == department)
    if document_type:
        query = query.filter(Document.document_type == document_type)
    if access_level:
        query = query.filter(Document.access_level == access_level)
        
    total_query = select(func.count()).select_from(query.subquery())
    total = await session.scalar(total_query)
    
    query = query.offset(skip).limit(limit)
    result = await session.execute(query)
    docs = result.scalars().all()
    
    for doc in docs:
        doc.document_id = str(doc.document_id)
        
    return DocumentListResponse(documents=docs, total=total or 0)

@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(document_id: str, session: AsyncSession = Depends(get_db)):
    query = select(Document).options(selectinload(Document.chunks)).filter(Document.document_id == document_id)
    result = await session.execute(query)
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    doc.document_id = str(doc.document_id)
    for c in doc.chunks:
        c.chunk_id = str(c.chunk_id)
    return doc

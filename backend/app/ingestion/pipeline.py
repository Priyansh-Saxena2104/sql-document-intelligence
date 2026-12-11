import uuid
from datetime import date
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.database.models import Document, DocumentChunk, MetadataTag, DocumentTag
from app.ingestion.parser import validate_file, extract_text
from app.ingestion.chunker import chunk_text

async def ingest_document(
    session: AsyncSession, 
    file_path: str, 
    title: str, 
    document_type: str, 
    department: str = None, 
    author: str = None, 
    publication_date: date = None, 
    access_level: str = 'public', 
    version: str = '1.0', 
    tags: List[str] = None
) -> dict:
    
    if not validate_file(file_path, settings.MAX_FILE_SIZE_MB):
        raise ValueError(f"File {file_path} is invalid or exceeds max size.")
    
    pages = extract_text(file_path)
    chunks = chunk_text(pages, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    
    doc_id = uuid.uuid4()
    
    new_doc = Document(
        document_id=doc_id,
        title=title,
        document_type=document_type,
        department=department,
        author=author,
        publication_date=publication_date,
        access_level=access_level,
        version=version,
        file_path=file_path
    )
    session.add(new_doc)
    
    doc_chunks = []
    for c in chunks:
        chunk_model = DocumentChunk(
            chunk_id=uuid.uuid4(),
            document_id=doc_id,
            chunk_index=c.chunk_index,
            content=c.content,
            page_number=c.page_number,
            section=c.section
        )
        doc_chunks.append(chunk_model)
    session.add_all(doc_chunks)
    
    if tags:
        for t_name in tags:
            tag_name = t_name.strip().lower()
            stmt = select(MetadataTag).where(MetadataTag.tag_name == tag_name)
            result = await session.execute(stmt)
            tag_obj = result.scalars().first()
            
            if not tag_obj:
                tag_obj = MetadataTag(tag_name=tag_name)
                session.add(tag_obj)
                await session.flush()
            
            doc_tag = DocumentTag(
                document_id=doc_id,
                tag_id=tag_obj.tag_id
            )
            session.add(doc_tag)
            
    await session.commit()
    
    return {
        "document_id": str(doc_id),
        "title": title,
        "num_chunks": len(doc_chunks),
        "status": "success"
    }

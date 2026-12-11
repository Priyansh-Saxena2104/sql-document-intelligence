import uuid
from datetime import datetime, date
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, Date, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database.connection import Base

class Document(Base):
    __tablename__ = 'documents'

    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    document_type: Mapped[str] = mapped_column(String(100), nullable=False)
    department: Mapped[str] = mapped_column(String(200), nullable=True)
    author: Mapped[str] = mapped_column(String(200), nullable=True)
    publication_date: Mapped[date] = mapped_column(Date, nullable=True)
    access_level: Mapped[str] = mapped_column(String(20), nullable=False, default='public')
    version: Mapped[str] = mapped_column(String(50), default='1.0')
    file_path: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    chunks: Mapped[list["DocumentChunk"]] = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    tags: Mapped[list["MetadataTag"]] = relationship("MetadataTag", secondary="document_tags", back_populates="documents")


class DocumentChunk(Base):
    __tablename__ = 'document_chunks'

    chunk_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('documents.document_id', ondelete='CASCADE'), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, nullable=True)
    section: Mapped[str] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    document: Mapped["Document"] = relationship("Document", back_populates="chunks")


class MetadataTag(Base):
    __tablename__ = 'metadata_tags'

    tag_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tag_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    documents: Mapped[list["Document"]] = relationship("Document", secondary="document_tags", back_populates="tags")


class DocumentTag(Base):
    __tablename__ = 'document_tags'

    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('documents.document_id', ondelete='CASCADE'), primary_key=True)
    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey('metadata_tags.tag_id', ondelete='CASCADE'), primary_key=True)


class Query(Base):
    __tablename__ = 'queries'

    query_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    retrieval_logs: Mapped[list["RetrievalLog"]] = relationship("RetrievalLog", back_populates="query", cascade="all, delete-orphan")
    feedbacks: Mapped[list["Feedback"]] = relationship("Feedback", back_populates="query", cascade="all, delete-orphan")


class RetrievalLog(Base):
    __tablename__ = 'retrieval_logs'

    log_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('queries.query_id'), nullable=True)
    sql_filter_time: Mapped[float] = mapped_column(Float, nullable=True)
    bm25_time: Mapped[float] = mapped_column(Float, nullable=True)
    faiss_time: Mapped[float] = mapped_column(Float, nullable=True)
    rrf_time: Mapped[float] = mapped_column(Float, nullable=True)
    llm_time: Mapped[float] = mapped_column(Float, nullable=True)
    total_latency: Mapped[float] = mapped_column(Float, nullable=True)
    number_of_candidates: Mapped[int] = mapped_column(Integer, nullable=True)
    top_k: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    query: Mapped["Query"] = relationship("Query", back_populates="retrieval_logs")


class Feedback(Base):
    __tablename__ = 'feedback'

    feedback_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('queries.query_id'), nullable=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=True)
    comment: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    query: Mapped["Query"] = relationship("Query", back_populates="feedbacks")

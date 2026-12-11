from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from app.database.connection import get_db
from app.database.queries import (
    get_documents_by_department,
    get_documents_by_type,
    get_recent_documents,
    get_most_retrieved_documents,
    get_avg_retrieval_latency,
    get_retrieval_stats_by_category,
    get_document_ranking_by_retrieval,
    get_document_access_distribution,
    get_performance_summary
)
from app.evaluation.evaluator import Evaluator

from sqlalchemy import text

router = APIRouter(prefix='', tags=['Analytics'])

@router.get("/analytics")
async def get_analytics(session: AsyncSession = Depends(get_db)):
    doc_count = await session.scalar(text("SELECT COUNT(*) FROM documents;")) or 0
    query_count = await session.scalar(text("SELECT COUNT(*) FROM queries;")) or 0
    avg_lat = await session.scalar(text("SELECT AVG(total_latency) FROM retrieval_logs;")) or 0.0
    
    return {
        "summary": {
            "total_documents": int(doc_count),
            "total_queries": int(query_count),
            "avg_latency_ms": round(float(avg_lat) * 1000, 1)
        },
        "document_stats": {
            "by_department": await get_documents_by_department(session),
            "by_type": await get_documents_by_type(session),
            "recent": await get_recent_documents(session, days=365),
            "access_distribution": await get_document_access_distribution(session)
        },
        "retrieval_stats": {
            "avg_latency": await get_avg_retrieval_latency(session),
            "most_retrieved": await get_most_retrieved_documents(session, limit=10),
            "performance_summary": await get_performance_summary(session),
            "ranking": await get_document_ranking_by_retrieval(session, limit=10),
            "by_category": await get_retrieval_stats_by_category(session)
        }
    }

@router.get("/evaluation")
async def run_evaluation(req: Request, session: AsyncSession = Depends(get_db)):
    evaluator = Evaluator()
    results = await evaluator.run_evaluation(
        session=session,
        bm25_retriever=req.app.state.bm25_retriever,
        faiss_retriever=req.app.state.faiss_retriever,
        sql_filter_instance=req.app.state.sql_filter,
        llm_gen=req.app.state.llm_generator
    )
    return results

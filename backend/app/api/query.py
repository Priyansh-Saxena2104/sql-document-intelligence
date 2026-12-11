from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import time
import uuid
from datetime import datetime

from app.database.connection import get_db
from app.database.models import Query as QueryModel, RetrievalLog
from app.config import BM25_TOP_K, FAISS_CANDIDATE_POOL, FINAL_TOP_K, RRF_K
from app.retrieval.rrf import reciprocal_rank_fusion

router = APIRouter(prefix='', tags=['Query'])

class QueryRequest(BaseModel):
    query_text: str
    access_level: str = 'public'
    debug_mode: bool = False
    top_k: int = 5
    use_sql_filter: bool = True
    use_bm25: bool = True
    use_faiss: bool = True
    use_rrf: bool = True

class QueryResponse(BaseModel):
    query_id: str
    answer: str
    sources: List[Dict[str, Any]]
    retrieval_details: Dict[str, Any]
    retrieval_stats: Dict[str, Any]
    performance: Dict[str, float]
    performance_metrics: Dict[str, float]
    debug_info: Optional[Dict[str, Any]] = None

@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    req: Request,
    session: AsyncSession = Depends(get_db)
):
    if request.access_level not in ['public', 'internal', 'confidential', 'restricted']:
        raise HTTPException(status_code=400, detail="Invalid access level")
        
    bm25_retriever = req.app.state.bm25_retriever
    faiss_retriever = req.app.state.faiss_retriever
    llm_generator = req.app.state.llm_generator
    sql_filter = req.app.state.sql_filter

    start_time = time.time()
    
    query_record = QueryModel(query_id=uuid.uuid4(), query_text=request.query_text, created_at=datetime.utcnow())
    session.add(query_record)
    await session.commit()
    
    timings = {}
    debug_info = {}
    eligible_doc_ids = None
    
    t0 = time.time()
    if request.use_sql_filter:
        extraction_res = await llm_generator.extract_query_constraints(request.query_text)
        constraints = extraction_res.get('constraints', {}) if isinstance(extraction_res, dict) else {}
        debug_info['extracted_constraints'] = constraints
        sql_res = await sql_filter.filter_documents(session, constraints, request.access_level)
        eligible_doc_ids = sql_res['document_ids']
        debug_info['sql_query'] = sql_res['sql_query']
        debug_info['sql_params'] = sql_res['parameters']
        timings['sql_filter_time'] = time.time() - t0
    else:
        timings['sql_filter_time'] = 0.0
        
    bm25_results = []
    t0 = time.time()
    if request.use_bm25:
        bm25_res = bm25_retriever.search(request.query_text, BM25_TOP_K, eligible_doc_ids)
        bm25_results = bm25_res['results']
        debug_info['bm25_raw'] = bm25_results
        timings['bm25_time'] = time.time() - t0
    else:
        timings['bm25_time'] = 0.0

    faiss_results = []
    t0 = time.time()
    if request.use_faiss:
        faiss_res = faiss_retriever.search(request.query_text, FAISS_CANDIDATE_POOL, eligible_doc_ids)
        faiss_results = faiss_res['results']
        debug_info['faiss_raw'] = faiss_results
        timings['faiss_time'] = time.time() - t0
    else:
        timings['faiss_time'] = 0.0
        
    final_evidence = []
    t0 = time.time()
    if request.use_rrf and request.use_bm25 and request.use_faiss and bm25_results and faiss_results:
        rrf_res = reciprocal_rank_fusion(bm25_results, faiss_results, RRF_K, FINAL_TOP_K)
        final_evidence = rrf_res['results']
        debug_info['rrf_details'] = final_evidence
    elif request.use_bm25 and bm25_results:
        final_evidence = bm25_results[:FINAL_TOP_K]
    elif request.use_faiss and faiss_results:
        final_evidence = faiss_results[:FINAL_TOP_K]
        
    timings['rrf_time'] = time.time() - t0
    
    t0 = time.time()
    answer_res = await llm_generator.generate_answer(request.query_text, final_evidence)
    timings['llm_time'] = time.time() - t0
    
    total_latency = time.time() - start_time
    
    log = RetrievalLog(
        log_id=uuid.uuid4(),
        query_id=query_record.query_id,
        sql_filter_time=timings['sql_filter_time'],
        bm25_time=timings['bm25_time'],
        faiss_time=timings['faiss_time'],
        rrf_time=timings['rrf_time'],
        llm_time=timings['llm_time'],
        total_latency=total_latency,
        number_of_candidates=len(eligible_doc_ids) if eligible_doc_ids is not None else 0,
        top_k=request.top_k
    )
    session.add(log)
    await session.commit()
    
    sources = []
    for ev in final_evidence:
        sources.append({
            "chunk_id": str(ev['chunk_id']),
            "document_id": str(ev.get('document_id', '')),
            "content": ev['content'],
            "score": ev.get('score', ev.get('rrf_score', 0)),
            "page_number": ev.get('page_number'),
            "section": ev.get('section'),
            "title": ev.get('title')
        })
        
    return QueryResponse(
        query_id=str(query_record.query_id),
        answer=answer_res['answer'],
        sources=sources[:request.top_k],
        retrieval_details={"candidates": len(eligible_doc_ids) if eligible_doc_ids is not None else "All"},
        retrieval_stats={
            "sql_candidates": len(eligible_doc_ids) if eligible_doc_ids is not None else 0,
            "bm25_results": len(bm25_results),
            "faiss_results": len(faiss_results),
            "rrf_final": len(final_evidence)
        },
        performance={
            "sql_filter_time": timings['sql_filter_time'],
            "bm25_time": timings['bm25_time'],
            "faiss_time": timings['faiss_time'],
            "rrf_time": timings['rrf_time'],
            "llm_time": timings['llm_time'],
            "total_latency": total_latency
        },
        performance_metrics={
            "sql_time_ms": timings['sql_filter_time'] * 1000,
            "bm25_time_ms": timings['bm25_time'] * 1000,
            "faiss_time_ms": timings['faiss_time'] * 1000,
            "rrf_time_ms": timings['rrf_time'] * 1000,
            "llm_time_ms": timings['llm_time'] * 1000,
            "total_time_ms": total_latency * 1000
        },
        debug_info=debug_info if request.debug_mode else None
    )

@router.get("/queries")
async def list_queries(session: AsyncSession = Depends(get_db)):
    query = select(QueryModel).order_by(QueryModel.created_at.desc()).limit(50)
    result = await session.execute(query)
    return result.scalars().all()

@router.get("/retrieval/{query_id}")
async def get_retrieval(query_id: str, session: AsyncSession = Depends(get_db)):
    query = select(RetrievalLog).filter(RetrievalLog.query_id == query_id)
    result = await session.execute(query)
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log

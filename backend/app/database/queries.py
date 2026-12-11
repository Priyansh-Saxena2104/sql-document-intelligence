from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import List, Dict, Any

async def get_documents_by_department(session: AsyncSession, department: str = None) -> List[Dict[str, Any]]:
    if department:
        query = text("""
            SELECT department, COUNT(*) AS document_count
            FROM documents
            WHERE department = :department
            GROUP BY department;
        """)
        result = await session.execute(query, {"department": department})
    else:
        query = text("""
            SELECT COALESCE(department, 'Unspecified') AS department, COUNT(*) AS document_count
            FROM documents
            GROUP BY department
            ORDER BY document_count DESC;
        """)
        result = await session.execute(query)
    return [dict(row._mapping) for row in result]

async def get_documents_by_type(session: AsyncSession, doc_type: str = None) -> List[Dict[str, Any]]:
    if doc_type:
        query = text("""
            SELECT document_type, COUNT(*) AS doc_count
            FROM documents
            WHERE document_type = :doc_type
            GROUP BY document_type;
        """)
        result = await session.execute(query, {"doc_type": doc_type})
    else:
        query = text("""
            SELECT COALESCE(document_type, 'Other') AS document_type, COUNT(*) AS doc_count
            FROM documents
            GROUP BY document_type
            ORDER BY doc_count DESC;
        """)
        result = await session.execute(query)
    return [dict(row._mapping) for row in result]

async def get_recent_documents(session: AsyncSession, days: int = 365) -> List[Dict[str, Any]]:
    query = text("""
        SELECT title, publication_date
        FROM documents
        WHERE publication_date >= CURRENT_DATE - INTERVAL '1 day' * :days;
    """)
    result = await session.execute(query, {"days": days})
    return [dict(row._mapping) for row in result]

async def get_most_retrieved_documents(session: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    query = text("""
        SELECT d.title, COUNT(rl.log_id) AS retrieval_count
        FROM documents d
        JOIN document_chunks dc ON d.document_id = dc.document_id
        JOIN queries q ON q.query_text ILIKE '%' || d.title || '%'
        JOIN retrieval_logs rl ON q.query_id = rl.query_id
        GROUP BY d.title
        ORDER BY retrieval_count DESC
        LIMIT :limit;
    """)
    result = await session.execute(query, {"limit": limit})
    return [dict(row._mapping) for row in result]

async def get_avg_retrieval_latency(session: AsyncSession) -> List[Dict[str, Any]]:
    query = text("""
        SELECT 
            CASE 
                WHEN top_k <= 5 THEN 'Low Top-K'
                WHEN top_k <= 10 THEN 'Medium Top-K'
                ELSE 'High Top-K'
            END AS config_category,
            AVG(total_latency) AS avg_latency
        FROM retrieval_logs
        GROUP BY 
            CASE 
                WHEN top_k <= 5 THEN 'Low Top-K'
                WHEN top_k <= 10 THEN 'Medium Top-K'
                ELSE 'High Top-K'
            END;
    """)
    result = await session.execute(query)
    return [dict(row._mapping) for row in result]

async def get_retrieval_stats_by_category(session: AsyncSession) -> List[Dict[str, Any]]:
    query = text("""
        WITH query_doc_mapping AS (
            SELECT q.query_id, d.department
            FROM queries q
            CROSS JOIN documents d
            WHERE d.department IS NOT NULL
        )
        SELECT qdm.department, COUNT(rl.log_id) as total_retrievals, AVG(rl.total_latency) as avg_latency
        FROM query_doc_mapping qdm
        JOIN retrieval_logs rl ON qdm.query_id = rl.query_id
        GROUP BY qdm.department;
    """)
    result = await session.execute(query)
    return [dict(row._mapping) for row in result]

async def get_document_ranking_by_retrieval(session: AsyncSession, limit: int = 10) -> List[Dict[str, Any]]:
    query = text("""
        WITH doc_stats AS (
            SELECT department, title, COUNT(*) AS ret_count
            FROM documents
            GROUP BY department, title
        )
        SELECT department, title, ret_count,
               RANK() OVER(PARTITION BY department ORDER BY ret_count DESC) as rank_in_dept,
               ROW_NUMBER() OVER(ORDER BY ret_count DESC) as overall_row_num
        FROM doc_stats
        ORDER BY ret_count DESC
        LIMIT :limit;
    """)
    result = await session.execute(query, {"limit": limit})
    return [dict(row._mapping) for row in result]

async def get_filtered_candidates(
    session: AsyncSession, 
    department: str = None, 
    doc_type: str = None, 
    start_date: str = None, 
    end_date: str = None, 
    access_level: str = 'public', 
    tags: List[str] = None
) -> List[Dict[str, Any]]:
    
    where_clauses = ["access_level = :access_level"]
    params = {"access_level": access_level}
    
    if department:
        where_clauses.append("department = :department")
        params["department"] = department
        
    if doc_type:
        where_clauses.append("document_type = :doc_type")
        params["doc_type"] = doc_type
        
    if start_date:
        where_clauses.append("publication_date >= :start_date")
        params["start_date"] = start_date
        
    if end_date:
        where_clauses.append("publication_date <= :end_date")
        params["end_date"] = end_date
        
    if tags:
        # Assuming finding ANY tag in the list
        where_clauses.append(
            "document_id IN ("
            "SELECT dt.document_id "
            "FROM document_tags dt "
            "JOIN metadata_tags mt ON dt.tag_id = mt.tag_id "
            "WHERE mt.tag_name = ANY(:tags)"
            ")"
        )
        params["tags"] = tags
        
    where_sql = " AND ".join(where_clauses)
    
    query = text(f"""
        SELECT title, department, publication_date, document_type, access_level
        FROM documents
        WHERE {where_sql}
    """)
    
    result = await session.execute(query, params)
    return [dict(row._mapping) for row in result]

async def get_document_access_distribution(session: AsyncSession) -> List[Dict[str, Any]]:
    query = text("""
        SELECT access_level,
               COUNT(*) as level_count,
               (COUNT(*) * 100.0 / NULLIF((SELECT COUNT(*) FROM documents), 0)) as percentage
        FROM documents
        GROUP BY access_level;
    """)
    result = await session.execute(query)
    return [dict(row._mapping) for row in result]

async def get_performance_summary(session: AsyncSession) -> List[Dict[str, Any]]:
    query = text("""
        WITH latency_stats AS (
            SELECT query_id, total_latency,
                   AVG(total_latency) OVER() as global_avg,
                   PERCENT_RANK() OVER(ORDER BY total_latency) as latency_percentile
            FROM retrieval_logs
        )
        SELECT query_id, total_latency, global_avg, latency_percentile
        FROM latency_stats
        WHERE latency_percentile > 0.9
        ORDER BY total_latency DESC;
    """)
    result = await session.execute(query)
    return [dict(row._mapping) for row in result]

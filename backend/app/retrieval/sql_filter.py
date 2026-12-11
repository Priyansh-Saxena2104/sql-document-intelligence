import time
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

class SQLFilter:
    ACCESS_HIERARCHY = {
        'public': ['public'],
        'internal': ['public', 'internal'],
        'confidential': ['public', 'internal', 'confidential'],
        'restricted': ['public', 'internal', 'confidential', 'restricted']
    }

    async def filter_documents(self, session: AsyncSession, constraints: dict, access_level: str = 'public') -> dict:
        start_time = time.perf_counter()
        
        allowed_access = self.ACCESS_HIERARCHY.get(access_level.lower(), ['public'])
        
        query = "SELECT DISTINCT d.document_id FROM documents d "
        joins = []
        where_clauses = ["d.access_level = ANY(:access_levels)"]
        params = {"access_levels": allowed_access}
        
        if constraints.get('tags'):
            joins.append("JOIN document_tags dt ON d.document_id = dt.document_id")
            joins.append("JOIN metadata_tags mt ON dt.tag_id = mt.tag_id")
            where_clauses.append("mt.tag_name = ANY(:tags)")
            params["tags"] = [t.lower() for t in constraints['tags']]
            
        if constraints.get('department'):
            where_clauses.append("d.department = :department")
            params["department"] = constraints['department']
            
        if constraints.get('document_type'):
            where_clauses.append("d.document_type = :document_type")
            params["document_type"] = constraints['document_type']
            
        if constraints.get('author'):
            where_clauses.append("d.author = :author")
            params["author"] = constraints['author']
            
        if constraints.get('start_date'):
            where_clauses.append("d.publication_date >= :start_date")
            params["start_date"] = constraints['start_date']
            
        if constraints.get('end_date'):
            where_clauses.append("d.publication_date <= :end_date")
            params["end_date"] = constraints['end_date']
            
        if constraints.get('keyword'):
            where_clauses.append("d.title ILIKE :keyword")
            params["keyword"] = f"%{constraints['keyword']}%"
            
        full_query = query + " " + " ".join(joins) + " WHERE " + " AND ".join(where_clauses)
        
        result = await session.execute(text(full_query), params)
        doc_ids = [str(row[0]) for row in result.all()]
        
        end_time = time.perf_counter()
        
        return {
            'document_ids': doc_ids,
            'sql_query': full_query,
            'parameters': params,
            'candidate_count': len(doc_ids),
            'filter_time_ms': (end_time - start_time) * 1000
        }

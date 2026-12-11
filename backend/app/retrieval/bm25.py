import time
import string
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from rank_bm25 import BM25Okapi

from app.database.models import Document, DocumentChunk

class BM25Retriever:
    def __init__(self):
        self.index = None
        self.chunks = []
        self.tokenized_corpus = []
        self.is_built = False
        
    def _tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        text = text.lower()
        for p in string.punctuation:
            text = text.replace(p, " ")
        return text.split()
    
    async def build_index(self, session: AsyncSession) -> int:
        stmt = select(DocumentChunk, Document.title).join(Document, DocumentChunk.document_id == Document.document_id)
        result = await session.execute(stmt)
        
        self.chunks = []
        self.tokenized_corpus = []
        
        for chunk, title in result:
            self.chunks.append({
                'chunk_id': str(chunk.chunk_id),
                'document_id': str(chunk.document_id),
                'content': chunk.content,
                'page_number': chunk.page_number,
                'section': chunk.section,
                'title': title
            })
            self.tokenized_corpus.append(self._tokenize(chunk.content))
            
        if self.tokenized_corpus:
            self.index = BM25Okapi(self.tokenized_corpus)
            self.is_built = True
            
        return len(self.chunks)
    
    def search(self, query: str, top_k: int = 20, eligible_doc_ids: List[str] = None) -> dict:
        start_time = time.perf_counter()
        
        if not self.is_built or not self.index:
            return {'results': [], 'search_time_ms': 0, 'total_candidates': 0}
            
        tokenized_query = self._tokenize(query)
        scores = self.index.get_scores(tokenized_query)
        
        results = []
        for i, score in enumerate(scores):
            chunk_info = self.chunks[i]
            if eligible_doc_ids is None or chunk_info['document_id'] in eligible_doc_ids:
                if score > 0:
                    results.append((score, chunk_info))
                    
        results.sort(key=lambda x: x[0], reverse=True)
        top_results = results[:top_k]
        
        formatted_results = []
        for rank, (score, chunk_info) in enumerate(top_results, 1):
            formatted_results.append({
                'chunk_id': chunk_info['chunk_id'],
                'document_id': chunk_info['document_id'],
                'score': float(score),
                'rank': rank,
                'content': chunk_info['content'],
                'page_number': chunk_info['page_number'],
                'section': chunk_info['section'],
                'title': chunk_info['title']
            })
            
        end_time = time.perf_counter()
        
        return {
            'results': formatted_results,
            'search_time_ms': (end_time - start_time) * 1000,
            'total_candidates': len(results)
        }

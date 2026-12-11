import os
import json
import time
import numpy as np
import faiss
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.database.models import Document, DocumentChunk

class FAISSRetriever:
    def __init__(self):
        self.index = None
        self.model = None
        self.chunks = []
        self.is_built = False
        
    def load_model(self):
        if self.model is None:
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
            
    async def build_index(self, session: AsyncSession) -> int:
        self.load_model()
        
        stmt = select(DocumentChunk, Document.title).join(Document, DocumentChunk.document_id == Document.document_id)
        result = await session.execute(stmt)
        
        self.chunks = []
        contents = []
        
        for chunk, title in result:
            self.chunks.append({
                'chunk_id': str(chunk.chunk_id),
                'document_id': str(chunk.document_id),
                'content': chunk.content,
                'page_number': chunk.page_number,
                'section': chunk.section,
                'title': title
            })
            contents.append(chunk.content)
            
        if not contents:
            return 0
            
        embeddings = self.model.encode(contents, convert_to_numpy=True)
        faiss.normalize_L2(embeddings)
        
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)
        self.is_built = True
        
        return len(self.chunks)
        
    def save_index(self, path: str):
        if not self.is_built:
            return
        os.makedirs(path, exist_ok=True)
        faiss.write_index(self.index, os.path.join(path, "faiss.index"))
        with open(os.path.join(path, "chunks.json"), "w", encoding="utf-8") as f:
            json.dump(self.chunks, f)
            
    def load_index(self, path: str):
        index_path = os.path.join(path, "faiss.index")
        chunks_path = os.path.join(path, "chunks.json")
        if os.path.exists(index_path) and os.path.exists(chunks_path):
            self.index = faiss.read_index(index_path)
            with open(chunks_path, "r", encoding="utf-8") as f:
                self.chunks = json.load(f)
            self.is_built = True
            self.load_model()
            
    def search(self, query: str, candidate_pool: int = 50, eligible_doc_ids: List[str] = None) -> dict:
        start_time = time.perf_counter()
        
        if not self.is_built or not self.index:
            return {'results': [], 'search_time_ms': 0, 'total_candidates': 0}
            
        self.load_model()
        query_emb = self.model.encode([query], convert_to_numpy=True)
        faiss.normalize_L2(query_emb)
        
        search_k = candidate_pool if eligible_doc_ids else min(candidate_pool, len(self.chunks))
        if search_k > len(self.chunks):
            search_k = len(self.chunks)
            
        scores, indices = self.index.search(query_emb, search_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue
            chunk_info = self.chunks[idx]
            if eligible_doc_ids is None or chunk_info['document_id'] in eligible_doc_ids:
                results.append({
                    'chunk_info': chunk_info,
                    'score': float(scores[0][i])
                })
                
        results.sort(key=lambda x: x['score'], reverse=True)
        
        formatted_results = []
        for rank, res in enumerate(results, 1):
            info = res['chunk_info']
            formatted_results.append({
                'chunk_id': info['chunk_id'],
                'document_id': info['document_id'],
                'similarity_score': res['score'],
                'rank': rank,
                'content': info['content'],
                'page_number': info['page_number'],
                'section': info['section'],
                'title': info['title']
            })
            
        end_time = time.perf_counter()
        
        return {
            'results': formatted_results,
            'search_time_ms': (end_time - start_time) * 1000,
            'total_candidates': len(results)
        }

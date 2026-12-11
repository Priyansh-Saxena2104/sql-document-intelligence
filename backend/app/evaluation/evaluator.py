import json
import os
import time
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from app.evaluation.metrics import precision_at_k, recall_at_k, mrr, ndcg_at_k
from app.config import BM25_TOP_K, FAISS_CANDIDATE_POOL, FINAL_TOP_K, RRF_K
from app.retrieval.rrf import reciprocal_rank_fusion

class Evaluator:
    def __init__(self, dataset_path: str = "data/evaluation/dataset.json"):
        self.dataset_path = dataset_path

    async def run_evaluation(
        self, 
        session: AsyncSession, 
        bm25_retriever, 
        faiss_retriever, 
        sql_filter_instance, 
        llm_gen
    ) -> Dict[str, Any]:
        
        if not os.path.exists(self.dataset_path):
            return {"error": f"Dataset not found at {self.dataset_path}"}
            
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
            
        queries = dataset.get("queries", [])
        if not queries:
            return {"error": "No queries found in dataset"}
            
        configs = {
            'A': {'name': 'BM25 Only', 'use_sql': False, 'use_bm25': True, 'use_faiss': False, 'use_rrf': False},
            'B': {'name': 'FAISS Only', 'use_sql': False, 'use_bm25': False, 'use_faiss': True, 'use_rrf': False},
            'C': {'name': 'Hybrid (No SQL)', 'use_sql': False, 'use_bm25': True, 'use_faiss': True, 'use_rrf': True},
            'D': {'name': 'Full System (SQL + Hybrid)', 'use_sql': True, 'use_bm25': True, 'use_faiss': True, 'use_rrf': True}
        }
        
        results = {
            'configurations': {},
            'k_values': [3, 5, 10],
            'num_queries': len(queries),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        for config_key, config in configs.items():
            metrics = {'precision@3': 0, 'precision@5': 0, 'precision@10': 0,
                       'recall@3': 0, 'recall@5': 0, 'recall@10': 0,
                       'mrr': 0, 'ndcg@3': 0, 'ndcg@5': 0, 'ndcg@10': 0}
            latencies = []
            
            for q_data in queries:
                query_text = q_data["query_text"]
                relevant_ids = q_data.get("relevant_chunk_ids", [])
                access_level = q_data.get("access_level", "public")
                
                t_start = time.time()
                
                eligible_doc_ids = None
                if config['use_sql']:
                    extraction_res = await llm_gen.extract_query_constraints(query_text)
                    constraints = extraction_res.get('constraints', {}) if isinstance(extraction_res, dict) else {}
                    sql_res = await sql_filter_instance.filter_documents(session, constraints, access_level)
                    eligible_doc_ids = sql_res['document_ids']
                    
                bm25_res = []
                if config['use_bm25']:
                    bm25_out = bm25_retriever.search(query_text, BM25_TOP_K, eligible_doc_ids)
                    bm25_res = bm25_out['results']
                    
                faiss_res = []
                if config['use_faiss']:
                    faiss_out = faiss_retriever.search(query_text, FAISS_CANDIDATE_POOL, eligible_doc_ids)
                    faiss_res = faiss_out['results']
                    
                final_evidence = []
                if config['use_rrf'] and bm25_res and faiss_res:
                    rrf_out = reciprocal_rank_fusion(bm25_res, faiss_res, RRF_K, FINAL_TOP_K)
                    final_evidence = rrf_out['results']
                elif config['use_bm25'] and bm25_res:
                    final_evidence = bm25_res[:FINAL_TOP_K]
                elif config['use_faiss'] and faiss_res:
                    final_evidence = faiss_res[:FINAL_TOP_K]
                    
                t_end = time.time()
                latencies.append(t_end - t_start)
                
                retrieved_ids = [str(ev['chunk_id']) for ev in final_evidence]
                
                for k in results['k_values']:
                    metrics[f'precision@{k}'] += precision_at_k(retrieved_ids, relevant_ids, k)
                    metrics[f'recall@{k}'] += recall_at_k(retrieved_ids, relevant_ids, k)
                    metrics[f'ndcg@{k}'] += ndcg_at_k(retrieved_ids, relevant_ids, k)
                    
                metrics['mrr'] += mrr(retrieved_ids, relevant_ids)
                
            num_q = len(queries)
            avg_metrics = {k: v / num_q for k, v in metrics.items()}
            avg_latency = sum(latencies) / num_q if num_q > 0 else 0
            
            results['configurations'][config_key] = {
                'name': config['name'],
                'metrics': avg_metrics,
                'avg_latency': avg_latency
            }
            
        return results

import time
from typing import List, Dict, Any

def reciprocal_rank_fusion(bm25_results: List[Dict[str, Any]], faiss_results: List[Dict[str, Any]], k: int = 60, top_k: int = 5) -> Dict[str, Any]:
    start_time = time.perf_counter()
    
    rrf_scores = {}
    chunk_metadata = {}
    
    for res in bm25_results:
        chunk_id = res['chunk_id']
        if chunk_id not in rrf_scores:
            rrf_scores[chunk_id] = {'bm25_rank': None, 'faiss_rank': None, 'bm25_score': None, 'faiss_score': None, 'rrf_total': 0.0}
            chunk_metadata[chunk_id] = {k_v: v for k_v, v in res.items() if k_v not in ['rank', 'score', 'similarity_score']}
            
        rrf_scores[chunk_id]['bm25_rank'] = res['rank']
        rrf_scores[chunk_id]['bm25_score'] = res['score']
        rrf_scores[chunk_id]['rrf_total'] += 1.0 / (k + res['rank'])
        
    for res in faiss_results:
        chunk_id = res['chunk_id']
        if chunk_id not in rrf_scores:
            rrf_scores[chunk_id] = {'bm25_rank': None, 'faiss_rank': None, 'bm25_score': None, 'faiss_score': None, 'rrf_total': 0.0}
            chunk_metadata[chunk_id] = {k_v: v for k_v, v in res.items() if k_v not in ['rank', 'score', 'similarity_score']}
            
        rrf_scores[chunk_id]['faiss_rank'] = res['rank']
        rrf_scores[chunk_id]['faiss_score'] = res['similarity_score']
        rrf_scores[chunk_id]['rrf_total'] += 1.0 / (k + res['rank'])
        
    sorted_chunks = sorted(rrf_scores.items(), key=lambda x: x[1]['rrf_total'], reverse=True)
    
    results = []
    for rank, (chunk_id, scores) in enumerate(sorted_chunks[:top_k], 1):
        meta = chunk_metadata[chunk_id]
        results.append({
            'chunk_id': chunk_id,
            'document_id': meta['document_id'],
            'bm25_rank': scores['bm25_rank'],
            'faiss_rank': scores['faiss_rank'],
            'bm25_score': scores['bm25_score'],
            'faiss_score': scores['faiss_score'],
            'rrf_score': scores['rrf_total'],
            'final_rank': rank,
            'content': meta['content'],
            'page_number': meta.get('page_number'),
            'section': meta.get('section'),
            'title': meta['title']
        })
        
    end_time = time.perf_counter()
    
    return {
        'results': results,
        'fusion_time_ms': (end_time - start_time) * 1000
    }

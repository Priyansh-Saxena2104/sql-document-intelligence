from typing import List
import math

def precision_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    if k == 0 or not retrieved_ids:
        return 0.0
    top_k = retrieved_ids[:k]
    relevant_set = set(relevant_ids)
    hits = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return hits / len(top_k)

def recall_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    if not relevant_ids or k == 0 or not retrieved_ids:
        return 0.0
    top_k = retrieved_ids[:k]
    relevant_set = set(relevant_ids)
    hits = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return hits / len(relevant_set)

def mrr(retrieved_ids: List[str], relevant_ids: List[str]) -> float:
    relevant_set = set(relevant_ids)
    for i, doc_id in enumerate(retrieved_ids):
        if doc_id in relevant_set:
            return 1.0 / (i + 1)
    return 0.0

def ndcg_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    if k == 0 or not retrieved_ids or not relevant_ids:
        return 0.0
    
    relevant_set = set(relevant_ids)
    top_k = retrieved_ids[:k]
    
    dcg = 0.0
    for i, doc_id in enumerate(top_k):
        if doc_id in relevant_set:
            dcg += 1.0 / math.log2(i + 2)
            
    idcg = 0.0
    ideal_hits = min(k, len(relevant_ids))
    for i in range(ideal_hits):
        idcg += 1.0 / math.log2(i + 2)
        
    return dcg / idcg if idcg > 0 else 0.0

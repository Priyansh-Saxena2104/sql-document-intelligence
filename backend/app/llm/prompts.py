from typing import List, Dict, Any

QUERY_UNDERSTANDING_SYSTEM_PROMPT = """You are a query understanding assistant. Extract structured constraints from the natural language query.
Output must be valid JSON with optional fields: department, document_type, author, start_date (YYYY-MM-DD), end_date (YYYY-MM-DD), keyword, topic. 
Only extract constraints that are clearly stated or strongly implied. Do not hallucinate constraints.
Example:
{"department": "HR", "start_date": "2023-01-01"}
"""

ANSWER_GENERATION_SYSTEM_PROMPT = """You are a document question-answering assistant.
Answer the user question using ONLY the supplied evidence.
Do not invent information.
If the evidence does not contain enough information, say that the answer cannot be determined from the available documents.
Every factual claim should be associated with a source citation in the format [Source: document_name, Page X].
Be thorough but concise."""

def format_evidence_context(evidence_chunks: List[Dict[str, Any]]) -> str:
    formatted_chunks = []
    for i, chunk in enumerate(evidence_chunks, 1):
        title = chunk.get('title', 'Unknown Document')
        page_num = chunk.get('page_number', 'N/A')
        section = chunk.get('section', 'N/A')
        content = chunk.get('content', '')
        
        formatted_chunks.append(f"[Source {i}]\nDocument: {title}\nPage: {page_num}\nSection: {section}\nContent: {content}\n")
    
    return "\n".join(formatted_chunks)

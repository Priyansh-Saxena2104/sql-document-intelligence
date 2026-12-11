import time
import json
from typing import List, Dict, Any
from app.config import settings
from app.llm.prompts import QUERY_UNDERSTANDING_SYSTEM_PROMPT, ANSWER_GENERATION_SYSTEM_PROMPT, format_evidence_context

class LLMGenerator:
    def __init__(self):
        from openai import AsyncOpenAI
        api_key = settings.OPENAI_API_KEY.strip() if settings.OPENAI_API_KEY else ""
        self.has_api_key = bool(api_key)
        self.client = AsyncOpenAI(api_key=api_key or "sk-dummy-key", base_url=settings.OPENAI_BASE_URL)
        self.model = settings.OPENAI_MODEL
        
    async def extract_query_constraints(self, query: str) -> dict:
        start_time = time.perf_counter()
        constraints = {}
        raw_response = ""
        
        if self.has_api_key:
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": QUERY_UNDERSTANDING_SYSTEM_PROMPT},
                        {"role": "user", "content": query}
                    ],
                    response_format={"type": "json_object"},
                    timeout=5.0
                )
                raw_response = response.choices[0].message.content
                constraints = json.loads(raw_response)
            except Exception as e:
                raw_response = f"LLM constraint extraction error: {str(e)}"
                constraints = self._fallback_constraint_extraction(query)
        else:
            constraints = self._fallback_constraint_extraction(query)
            raw_response = "Extracted via rule-based fallback (no OpenAI API key configured)"
            
        end_time = time.perf_counter()
        
        return {
            'constraints': constraints,
            'extraction_time_ms': (end_time - start_time) * 1000,
            'raw_response': raw_response
        }
        
    def _fallback_constraint_extraction(self, query: str) -> dict:
        constraints = {}
        q_lower = query.lower()
        
        # Department extraction
        departments = ['it', 'hr', 'finance', 'engineering', 'legal', 'operations', 'marketing', 'sales']
        for dept in departments:
            if dept in q_lower.split() or f"department {dept}" in q_lower or f"{dept} department" in q_lower:
                constraints['department'] = dept.upper() if dept in ['it', 'hr'] else dept.capitalize()
                break
                
        # Document type extraction
        doc_types = ['policy', 'report', 'memo', 'manual', 'specification', 'guideline']
        for dt in doc_types:
            if dt in q_lower:
                constraints['document_type'] = dt
                break
                
        return constraints

    async def generate_answer(self, query: str, evidence_chunks: List[Dict[str, Any]]) -> dict:
        start_time = time.perf_counter()
        
        if not evidence_chunks:
            return {
                'answer': "No relevant evidence chunks were found matching your query. Try rephrasing or uploading relevant documents.",
                'generation_time_ms': (time.perf_counter() - start_time) * 1000,
                'context_used': "",
                'model': self.model
            }
            
        context = format_evidence_context(evidence_chunks)
        full_prompt = f"Evidence:\n{context}\n\nUser Question:\n{query}"
        
        answer = None
        if self.has_api_key:
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": ANSWER_GENERATION_SYSTEM_PROMPT},
                        {"role": "user", "content": full_prompt}
                    ],
                    timeout=8.0
                )
                answer = response.choices[0].message.content
            except Exception:
                answer = self._fallback_synthesis(query, evidence_chunks)
        else:
            answer = self._fallback_synthesis(query, evidence_chunks)
            
        end_time = time.perf_counter()
        
        return {
            'answer': answer,
            'generation_time_ms': (end_time - start_time) * 1000,
            'context_used': context,
            'model': self.model
        }

    def _fallback_synthesis(self, query: str, evidence_chunks: List[Dict[str, Any]]) -> str:
        # Build an evidence-grounded extractive answer with structured citations
        top_chunks = evidence_chunks[:3]
        summaries = []
        
        for idx, chunk in enumerate(top_chunks, 1):
            title = chunk.get('title', 'Document')
            page = chunk.get('page_number', 1)
            content = chunk.get('content', '').strip()
            
            # Clean up content for preview
            preview_lines = [l.strip() for l in content.split('\n') if l.strip()]
            preview_text = " ".join(preview_lines[:5])
            if len(preview_text) > 280:
                preview_text = preview_text[:280] + "..."
                
            summaries.append(f"• {preview_text} [Source: {title}, Page {page}]")
            
        header = f"Based on retrieved documents matching **\"{query}\"**:\n\n"
        body = "\n\n".join(summaries)
        
        if not self.has_api_key:
            footer = "\n\n*(Extracted directly from top retrieved evidence sources. Set `OPENAI_API_KEY` in `backend/.env` for generative summarization.)*"
        else:
            footer = ""
            
        return header + body + footer

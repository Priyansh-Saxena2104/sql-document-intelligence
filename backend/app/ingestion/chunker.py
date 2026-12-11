import re
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import tiktoken

class ChunkData(BaseModel):
    content: str
    chunk_index: int
    page_number: Optional[int] = None
    section: Optional[str] = None

def chunk_text(pages: List[Dict[str, Any]], chunk_size: int = 500, chunk_overlap: int = 100) -> List[ChunkData]:
    encoding = tiktoken.get_encoding("cl100k_base")
    chunks = []
    chunk_index = 0

    for page in pages:
        text = page.get("text", "")
        page_num = page.get("page_number")
        
        # Split into lines to identify sections
        lines = text.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
                
            # Naive section header detection
            if line_stripped.isupper() or re.match(r'^\d+(\.\d+)*\s+[A-Z]', line_stripped):
                current_section = line_stripped
                
            current_content.append(line)
        
        # Tokenize and chunk
        full_text = "\n".join(current_content)
        tokens = encoding.encode(full_text)
        
        start = 0
        while start < len(tokens):
            end = min(start + chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text_str = encoding.decode(chunk_tokens)
            
            chunks.append(ChunkData(
                content=chunk_text_str,
                chunk_index=chunk_index,
                page_number=page_num,
                section=current_section
            ))
            chunk_index += 1
            start += chunk_size - chunk_overlap

    return chunks

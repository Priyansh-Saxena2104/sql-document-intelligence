import os
from typing import List, Dict, Any
import PyPDF2
from docx import Document

def validate_file(file_path: str, max_size_mb: int) -> bool:
    if not os.path.exists(file_path):
        return False
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > max_size_mb:
        return False
    return True

def extract_text_from_pdf(file_path: str) -> List[Dict[str, Any]]:
    pages = []
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                pages.append({"text": text, "page_number": i + 1})
    return pages

def extract_text_from_txt(file_path: str) -> List[Dict[str, Any]]:
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    return [{"text": text, "page_number": 1}]

def extract_text_from_docx(file_path: str) -> List[Dict[str, Any]]:
    doc = Document(file_path)
    text = "\n".join([para.text for para in doc.paragraphs if para.text])
    return [{"text": text, "page_number": 1}]

def extract_text(file_path: str) -> List[Dict[str, Any]]:
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".txt":
        return extract_text_from_txt(file_path)
    elif ext == ".docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

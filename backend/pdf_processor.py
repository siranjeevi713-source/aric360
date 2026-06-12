"""
ARIC 360 – PDF Text Extractor
Uses pypdf (pure Python – no compiler needed)
"""
import os


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using pypdf."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF not found: {file_path}")
    
    from pypdf import PdfReader
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    
    if not text.strip():
        raise ValueError("PDF contains no extractable text (may be scanned/image-based)")
    
    return text.strip()

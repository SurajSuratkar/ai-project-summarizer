import io
from typing import List, Tuple
from PyPDF2 import PdfReader
from pdfminer.high_level import extract_text as pdfminer_extract

def extract_text_pypdf2(file_bytes: bytes) -> Tuple[str, int]:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = len(reader.pages)
    texts = []
    for i in range(pages):
        try:
            texts.append(reader.pages[i].extract_text() or "")
        except Exception:
            texts.append("")
    return "\n".join(texts), pages

def extract_text(file_bytes: bytes) -> Tuple[str, int]:
    text, pages = extract_text_pypdf2(file_bytes)
    if text.strip():
        return text, pages
    # Fallback to pdfminer (better on some PDFs)
    try:
        txt = pdfminer_extract(io.BytesIO(file_bytes))
        return txt, max(1, txt.count("\f"))  # crude page estimate
    except Exception:
        return "", 0

def infer_title(text: str) -> str:
    # Heuristic: take the first non-empty line under 120 chars
    for line in text.splitlines():
        s = line.strip()
        if 8 <= len(s) <= 120:
            return s
    return "Untitled Paper"

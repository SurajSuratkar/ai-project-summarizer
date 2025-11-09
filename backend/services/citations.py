import re
from typing import List

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", re.I)
ARXIV_RE = re.compile(r"\barXiv:\d{4}\.\d{4,5}(?:v\d+)?\b", re.I)
URL_RE = re.compile(r"https?://\S+")

def extract_citations(text: str) -> List[str]:
    dois = DOI_RE.findall(text)
    arxiv = ARXIV_RE.findall(text)
    urls = URL_RE.findall(text)
    found = list(dict.fromkeys(dois + arxiv + urls))  # unique preserve order
    return found[:30]

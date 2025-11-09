# backend/models/schemas.py
from pydantic import BaseModel
from typing import List, Optional, Dict

class PaperSummary(BaseModel):
    filename: str
    title: Optional[str] = None
    pages: int
    summary: str
    citations: List[str]
    top_keywords: List[str]
    relevance: float

class IdeasBucket(BaseModel):
    easy: List[str]
    intermediate: List[str]
    advanced: List[str]

class IdeasResponse(BaseModel):
    topic: Optional[str]
    ideas: IdeasBucket

class ProcessResponse(BaseModel):
    papers: List[PaperSummary]
    ranked_order: List[int]
    ideas: IdeasResponse

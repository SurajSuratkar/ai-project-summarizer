import os
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from models.schemas import PaperSummary, IdeasResponse, ProcessResponse
from services.pdf_reader import extract_text, infer_title
from services.text_utils import keyword_candidates
from services.citations import extract_citations
from services.embeddings import embed_texts
from services.ranker import rank_papers_by_topic, dispersion_rank
from services.ideas import summarize_paper, generate_ideas
from config import UPLOAD_DIR, MAX_FILE_MB, MAX_PAPERS, TOP_K_IDEAS

app = FastAPI(title="AI Research Summarizer + Project Idea Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/process", response_model=ProcessResponse)
async def process_pdfs(
    files: List[UploadFile] = File(..., description="Multiple PDF files"),
    topic: Optional[str] = Form(None),
):
    if len(files) == 0:
        return ProcessResponse(papers=[], ranked_order=[], ideas=IdeasResponse(topic=topic, ideas=[]))

    if len(files) > MAX_PAPERS:
        files = files[:MAX_PAPERS]

    papers_raw = []
    for f in files:
        if not f.filename.lower().endswith(".pdf"):
            continue
        size_mb = 0
        if hasattr(f, "size") and f.size:
            size_mb = f.size / (1024 * 1024)
        content = await f.read()
        size_mb = max(size_mb, len(content) / (1024 * 1024))
        if size_mb > MAX_FILE_MB:
            continue
        text, pages = extract_text(content)
        if not text.strip():
            continue
        title = infer_title(text)
        papers_raw.append((f.filename, title, text, pages))

    if not papers_raw:
        return ProcessResponse(papers=[], ranked_order=[], ideas=IdeasResponse(topic=topic, ideas=[]))

    # Make abstracts/shorts for ranking: first 2k chars or first 30 sentences
    abstracts = []
    for _, _, text, _ in papers_raw:
        abstracts.append(text[:2000])

    if topic and topic.strip():
        ranking = rank_papers_by_topic(abstracts, topic.strip())
    else:
        ranking = dispersion_rank(abstracts)  # fallback

    # Summaries and metadata
    paper_summaries: List[PaperSummary] = []
    keypoints_for_ideas = []

    for i, (fname, title, text, pages) in enumerate(papers_raw):
        summary = summarize_paper(text, fname)
        citations = extract_citations(text)
        keywords = keyword_candidates(text, top_n=12)
        # find relevance score from ranking list
        rel_map = {idx: score for idx, score in ranking}
        relevance = rel_map.get(i, 0.0)
        paper_summaries.append(PaperSummary(
            filename=fname, title=title, pages=pages,
            summary=summary, citations=citations,
            top_keywords=keywords, relevance=relevance
        ))
        keypoints_for_ideas.append(f"Title: {title}\nKeywords: {', '.join(keywords)}\nSummary: {summary}")

    # sorted order of indices
    ranked_order = [idx for idx, _ in ranking]
    sorted_filenames = [papers_raw[i][0] for i in ranked_order]

    # Ideas grounded in ranked papers
    ideas_list = generate_ideas(topic or "", sorted_filenames, [keypoints_for_ideas[i] for i in ranked_order], k_each=TOP_K_IDEAS)

    return ProcessResponse(
        papers=paper_summaries,
        ranked_order=ranked_order,
        ideas=IdeasResponse(topic=topic, ideas=ideas_list),
    )

from typing import List, Tuple
import numpy as np
from .embeddings import embed_texts

def cosine(a, b):
    return float(np.dot(a, b))  # embeddings are normalized

def rank_papers_by_topic(abstracts: List[str], topic: str) -> List[Tuple[int, float]]:
    emb_abs = embed_texts(abstracts)
    emb_topic = embed_texts([topic])[0]
    scores = [cosine(e, emb_topic) for e in emb_abs]
    ranked = sorted(list(enumerate(scores)), key=lambda x: x[1], reverse=True)
    return ranked

def dispersion_rank(abstracts: List[str]) -> List[Tuple[int, float]]:
    # If no topic provided: rank by novelty-ish signal (distance from centroid)
    embs = embed_texts(abstracts)
    centroid = np.mean(embs, axis=0)
    scores = [(i, float(1.0 - np.dot(e, centroid))) for i, e in enumerate(embs)]
    ranked = sorted(scores, key=lambda x: x[1], reverse=True)
    return ranked

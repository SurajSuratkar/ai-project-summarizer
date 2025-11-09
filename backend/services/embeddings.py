import os
import faiss
import numpy as np
from typing import List, Tuple
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL, VECTOR_DIR
from pathlib import Path

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model

def embed_texts(texts: List[str]) -> np.ndarray:
    model = get_model()
    embs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True, normalize_embeddings=True)
    return embs

def build_faiss(embs: np.ndarray) -> faiss.IndexFlatIP:
    d = embs.shape[1]
    index = faiss.IndexFlatIP(d)
    index.add(embs.astype(np.float32))
    return index

def search(index: faiss.IndexFlatIP, query_emb: np.ndarray, top_k=5) -> Tuple[np.ndarray, np.ndarray]:
    D, I = index.search(query_emb.astype(np.float32), top_k)
    return D, I

def save_index(index: faiss.IndexFlatIP, path: str):
    Path(VECTOR_DIR).mkdir(exist_ok=True, parents=True)
    faiss.write_index(index, os.path.join(VECTOR_DIR, path))

def load_index(path: str) -> faiss.IndexFlatIP:
    return faiss.read_index(os.path.join(VECTOR_DIR, path))

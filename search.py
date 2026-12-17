import hashlib
import os
import re
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openai import OpenAI
from rank_bm25 import BM25Okapi

from corpus import CORPUS

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"), timeout=60)
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

CHUNKS = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=0).split_text(CORPUS)


def tok(t):
    return re.findall(r"[a-z0-9]+", t.lower())


def embed(texts):
    out = []
    for i in range(0, len(texts), 64):
        out.extend(d.embedding for d in client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 64]).data)
    return np.array(out)


# both indexes are built over the SAME chunks
BM25 = BM25Okapi([tok(c) for c in CHUNKS])
_f = Path(f"vectors_{hashlib.md5('|'.join(CHUNKS).encode()).hexdigest()[:10]}.npy")
_v = np.load(_f) if _f.exists() else embed(CHUNKS)
if not _f.exists():
    np.save(_f, _v)
VECS = _v / np.linalg.norm(_v, axis=1, keepdims=True)

_rr = None


def bm25_search(q, k=20):
    return [int(i) for i in np.argsort(BM25.get_scores(tok(q)))[::-1][:k]]


def vector_search(q, k=20):
    v = embed([q])[0]
    return [int(i) for i in np.argsort(VECS @ (v / np.linalg.norm(v)))[::-1][:k]]


def rrf(rankings, k=60):
    """Reciprocal Rank Fusion: score = sum of 1 / (k + rank) over every ranking."""
    scores = {}
    for ranking in rankings:
        for pos, i in enumerate(ranking):
            scores[i] = scores.get(i, 0) + 1 / (k + pos + 1)
    return sorted(scores, key=scores.get, reverse=True)


def hybrid_search(q, k=20):
    return rrf([bm25_search(q, k), vector_search(q, k)])[:k]


def hybrid_rerank(q, candidates=20, keep=5):
    """Retrieve the top 20 with hybrid search, rerank with a cross-encoder, keep the top 5."""
    global _rr
    if _rr is None:
        from sentence_transformers import CrossEncoder
        _rr = CrossEncoder(RERANK_MODEL)
    ids = hybrid_search(q, candidates)
    scores = _rr.predict([(q, CHUNKS[i]) for i in ids])
    return [ids[i] for i in np.argsort(scores)[::-1]][:keep]
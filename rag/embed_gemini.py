import os
import google.generativeai as genai
import numpy as np
from typing import List

_EMBED_MODEL = "models/text-embedding-004"

def _ensure_client():
    key = os.getenv("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_API_KEY not set. Set it in your environment or .env file.")
    genai.configure(api_key=key)

def embed_texts(texts: List[str], batch_size: int = 100) -> np.ndarray:
    """Return (N, D) embedding matrix for given texts using Gemini embeddings."""
    _ensure_client()
    all_vecs = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        resp = genai.embed_content(model=_EMBED_MODEL, content=batch)
        # Depending on library version, resp may be dict-like
        if isinstance(resp, dict):
            embeddings = resp.get("embedding", None) or resp.get("embeddings", None)
        else:
            embeddings = getattr(resp, "embedding", None) or getattr(resp, "embeddings", None)
        if embeddings is None:
            # Fallback for current SDK: resp['data'][i]['embedding'] pattern no longer used
            # The modern SDK returns a list in resp['embeddings'].
            embeddings = resp["embeddings"]
        # ensure list of vectors
        if isinstance(embeddings, dict) and "values" in embeddings:
            vectors = [embeddings["values"]]  # single input
        else:
            # list of dicts or lists
            vectors = [ (e["values"] if isinstance(e, dict) and "values" in e else e) for e in embeddings ]
        all_vecs.extend(vectors)
    return np.array(all_vecs, dtype=np.float32)

def embed_query(text: str) -> np.ndarray:
    return embed_texts([text])[0]
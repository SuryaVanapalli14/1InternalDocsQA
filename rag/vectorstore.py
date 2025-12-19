import os, json
import numpy as np
from typing import List, Dict, Tuple

class DiskVectorStore:
    """A tiny on-disk vector store for hackathons. Stores:
       - embeddings.npy (float32 matrix shape [N, D])
       - meta.json      (list of {text, metadata} aligned with embeddings)
    """
    def __init__(self, index_dir: str = ".index"):
        self.index_dir = index_dir
        self.emb_path = os.path.join(index_dir, "embeddings.npy")
        self.meta_path = os.path.join(index_dir, "meta.json")
        os.makedirs(index_dir, exist_ok=True)
        self.embeddings = None  # type: np.ndarray | None
        self.meta = []          # type: List[Dict]

    def save(self):
        if self.embeddings is None:
            raise ValueError("No embeddings to save.")
        np.save(self.emb_path, self.embeddings)
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.meta, f, ensure_ascii=False, indent=2)

    def load(self):
        if os.path.exists(self.emb_path) and os.path.exists(self.meta_path):
            self.embeddings = np.load(self.emb_path)
            with open(self.meta_path, "r", encoding="utf-8") as f:
                self.meta = json.load(f)
        else:
            raise FileNotFoundError("No index found. Build it first.")

    def build(self, docs: List[Dict], embed_fn):
        """docs: list of { 'text': str, 'metadata': {...} }
           embed_fn: callable(list[str]) -> np.ndarray
        """
        texts = [d['text'] for d in docs]
        self.embeddings = embed_fn(texts)
        self.meta = docs
        self.save()

    def search(self, query_vec: np.ndarray, top_k: int = 5) -> List[Tuple[float, Dict]]:
        if self.embeddings is None:
            self.load()
        # cosine similarity
        A = self.embeddings
        q = query_vec.astype(np.float32)
        # normalize
        A_norm = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-8)
        q_norm = q / (np.linalg.norm(q) + 1e-8)
        sims = A_norm @ q_norm
        idx = np.argsort(-sims)[:top_k]
        return [(float(sims[i]), self.meta[i]) for i in idx]
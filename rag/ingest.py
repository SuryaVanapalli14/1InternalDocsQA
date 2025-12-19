import os, io
from typing import List, Dict
from pypdf import PdfReader

def read_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def read_md(path: str) -> str:
    return read_txt(path)

def read_pdf(path: str) -> str:
    text_parts = []
    with open(path, "rb") as f:
        reader = PdfReader(f)
        for page in reader.pages:
            try:
                text_parts.append(page.extract_text() or "")
            except Exception:
                continue
    return "\n".join(text_parts)

EXT_READERS = {
    ".txt": read_txt,
    ".md": read_md,
    ".pdf": read_pdf,
}

def load_folder(folder: str) -> List[Dict]:
    """Return a list of {text, path} for supported files in folder (recursive)."""
    out = []
    for root, _, files in os.walk(folder):
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            if ext in EXT_READERS:
                p = os.path.join(root, name)
                try:
                    text = EXT_READERS[ext](p)
                    if text and text.strip():
                        out.append({"text": text, "path": p})
                except Exception:
                    # Skip unreadable files
                    continue
    return out
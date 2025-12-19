# Internal Docs Q&A Agent for Teams — Day 1 MVP

An MVP you can demo today: index your team's docs (Markdown/TXT/PDF) and ask natural-language questions via a Streamlit app.
Uses **Gemini** for both embeddings and answers (so it runs light without local ML downloads).

## Features (Day 1)
- Folder-based ingestion (drop docs in `./docs` and click **Build Index**).
- Chunking + metadata + local on-disk vector store (NumPy + JSON).
- Gemini embeddings (`text-embedding-004`) + Gemini generation (`gemini-1.5-flash` by default).
- Streamlit chat UI for Q&A.
- Sample docs included (`sample_docs/`) so you can demo immediately.
- Slack bot scaffold (optional) using Bolt for Python (hook up on Day 2).

## Quick Start

1) **Install dependencies** (preferably in a fresh venv):
```bash
pip install -r requirements.txt
```

2) **Set your environment variable** (use your Gemini API key):
- Linux/Mac:
```bash
export GOOGLE_API_KEY="YOUR_KEY"
```
- Windows (PowerShell):
```powershell
setx GOOGLE_API_KEY "YOUR_KEY"
$env:GOOGLE_API_KEY="YOUR_KEY"
```

3) **Put or copy docs** into the `docs/` folder (or keep the provided `sample_docs/`).

4) **Run the app**:
```bash
streamlit run app.py
```
Open the URL it prints (usually http://localhost:8501).

### Demo Flow
- Go to **1) Ingest** tab → choose a folder (`docs/` or `sample_docs/`) → Build Index.
- Go to **2) Ask** tab → try: _"What's our refund policy?"_ or _"How to request design assets?"_

## Repo Layout
```
.
├── app.py                 # Streamlit UI (Ingest + QA)
├── rag/
│   ├── __init__.py
│   ├── chunk.py           # Simple chunker
│   ├── ingest.py          # Load/parse files
│   ├── embed_gemini.py    # Gemini embeddings
│   ├── vectorstore.py     # Tiny disk vector store (NumPy + JSON)
│   └── qa.py              # RAG pipeline (retrieve + generate with Gemini)
├── slack_bot/
│   └── slack_app.py       # Optional Slack Bolt scaffold (Day 2)
├── docs/                  # Put your real docs here
├── sample_docs/           # Included example docs
│   ├── refund_policy.md
│   ├── design_assets.md
│   └── onboarding.md
├── requirements.txt
├── .env.example
└── README.md
```

## Day 2/3 Ideas
- Add connectors (Notion export → markdown; Google Drive API; Confluence export).
- Add re-ingestion watcher (auto-update index on file changes).
- Add access controls (per-team/per-space indices).
- Add answer citations with clickable sources and snippet previews.
- Ship the Slack bot (slash command `/askdocs`).

---

**Note:** For PDFs we use `pypdf`. For `.docx` you can install `python-docx` and add a loader if you want.
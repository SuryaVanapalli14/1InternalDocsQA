import os
import streamlit as st
from dotenv import load_dotenv
from rag.ingest import load_folder
from rag.chunk import make_docs_chunks
from rag.embed_gemini import embed_texts
from rag.vectorstore import DiskVectorStore
from rag.qa import answer_question

load_dotenv()

st.set_page_config(page_title="Internal Docs Q&A", page_icon="📚", layout="wide")
st.title("📚 Internal Docs Q&A — Day 1 MVP")

index_dir = os.getenv("INDEX_DIR", ".index")

tab_ingest, tab_ask = st.tabs(["1) Ingest", "2) Ask"])

with tab_ingest:
    st.subheader("Build / Rebuild the Index")
    folder = st.text_input("Docs folder path", value="sample_docs")
    max_chars = st.slider("Chunk size (chars)", min_value=400, max_value=2000, value=1000, step=100)
    overlap = st.slider("Overlap (chars)", min_value=50, max_value=500, value=200, step=50)
    if st.button("Build Index", type="primary"):
        with st.status("Loading and chunking documents...", expanded=True):
            files = load_folder(folder)
            st.write(f"Found {len(files)} files.")
            all_chunks = []
            for f in files:
                chunks = make_docs_chunks(f["text"], f["path"], max_chars=max_chars, overlap=overlap)
                all_chunks.extend(chunks)
            st.write(f"Total chunks: {len(all_chunks)}")

        if not all_chunks:
            st.error("No content to index. Check your folder path and file types (.md, .txt, .pdf).")
        else:
            with st.status("Embedding & saving index...", expanded=True):
                store = DiskVectorStore(index_dir=index_dir)
                texts = [c["text"] for c in all_chunks]
                embeddings = embed_texts(texts)
                # build/save
                store.build(all_chunks, lambda _: embeddings)
            st.success(f"Index built at {index_dir}!")

with tab_ask:
    st.subheader("Ask your docs")
    question = st.text_input("Your question", value="What's our refund policy?")
    top_k = st.slider("Retrieve top_k", 1, 8, 4)
    if st.button("Ask"):
        if not question.strip():
            st.warning("Enter a question.")
        else:
            with st.spinner("Thinking..."):
                try:
                    out = answer_question(question, index_dir=index_dir, top_k=top_k)
                    st.markdown("### Answer")
                    st.write(out["answer"])
                    st.markdown("### Sources")
                    for i, h in enumerate(out["hits"], start=1):
                        st.write(f"[{i}] {h['metadata'].get('source', 'unknown')}")
                except Exception as e:
                    st.error(str(e))
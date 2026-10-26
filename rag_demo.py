"""
rag_demo.py — RAG vs No-RAG: Side-by-Side Comparison
=====================================================
Give one prompt. The script asks the SAME question in two ways:

  MODE 1 (No RAG) : prompt goes directly to the LLM -> it can only
                    answer from what it learned during training.
  MODE 2 (RAG)    : your dataset is searched first, the matching
                    chunks are attached to the prompt, and the LLM
                    answers from YOUR data.

Setup:
  1. pip install -r requirements.txt
  2. Install Ollama (https://ollama.com) and run:  ollama pull llama3.2
     (OR set LLM_API_BASE + LLM_API_KEY env vars for an OpenAI-style API)
  3. python rag_demo.py "your question here"
"""

import json
import os
import sys

import requests

# ------------------------- CONFIG -------------------------
DATASET_FILE = "sample_dataset.json"      # .json or .xlsx
CHROMA_DIR = "chroma_store"               # local vector DB folder
COLLECTION_NAME = "my_dataset"
TOP_K = 3                                 # how many chunks to retrieve

# Option A: local LLM via Ollama (free, private, no API key)
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"

# Option B: any OpenAI-compatible API (Sarvam, OpenAI, Groq...)
#   export LLM_API_BASE="https://api.sarvamai.com/v1"
#   export LLM_API_KEY="your-key-here"
API_BASE = os.environ.get("LLM_API_BASE")
API_KEY = os.environ.get("LLM_API_KEY")
API_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")
# -----------------------------------------------------------


# ===================== STEP 1: LOAD DATASET =====================
def load_chunks(path: str) -> list[str]:
    """Read your Excel/JSON dataset and turn every row into a text chunk."""
    if path.endswith(".json"):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        chunks = []
        for item in data:
            # supports {"text": "..."} OR {"question": "...", "answer": "..."}
            if "text" in item:
                chunks.append(str(item["text"]).strip())
            elif "question" in item:
                chunks.append(
                    f"Q: {item['question']}\nA: {item.get('answer', '')}".strip()
                )
            else:
                # any dict -> flatten all values into one string
                chunks.append(" | ".join(f"{k}: {v}" for k, v in item.items()))
    elif path.endswith((".xlsx", ".xls")):
        import pandas as pd

        df = pd.read_excel(path)
        # every row becomes one chunk: "column_name: value column_name: value ..."
        chunks = [
            " | ".join(f"{col}: {row[col]}" for col in df.columns if pd.notna(row[col]))
            for _, row in df.iterrows()
        ]
    else:
        raise ValueError("Dataset must be .json or .xlsx")

    chunks = [c for c in chunks if c]
    print(f"[dataset] loaded {len(chunks)} chunks from {path}")
    return chunks


# ================== STEP 2: BUILD VECTOR STORE ==================
def build_vector_store(chunks: list[str]):
    """
    Embed every chunk (text -> numbers) and store it in ChromaDB.
    Uses ChromaDB's default embedding model (downloads once, ~80 MB).
    """
    import chromadb

    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    if collection.count() == len(chunks):
        print(f"[vector-store] reusing existing collection ({collection.count()} chunks)")
        return collection

    # rebuild from scratch (dataset changed?)
    if collection.count() > 0:
        print("[vector-store] dataset changed -> rebuilding collection")
        client.delete_collection(COLLECTION_NAME)
        collection = client.get_or_create_collection(name=COLLECTION_NAME)

    collection.add(
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))],
    )
    print(f"[vector-store] embedded and stored {len(chunks)} chunks")
    return collection


# ===================== STEP 3: RETRIEVAL (RAG) =====================
def retrieve(collection, question: str, k: int = TOP_K) -> list[str]:
    """Search the vector DB for the chunks most similar to the question."""
    result = collection.query(query_texts=[question], n_results=k)
    return result["documents"][0]  # list of top-k chunk strings


# ===================== STEP 4: ASK THE LLM =====================
def ask_llm(question: str, context: str | None = None) -> str:
    """
    Ask the LLM. If context is given -> RAG mode (grounded answer).
    If context is None     -> No-RAG mode (brain only).
    """
    if context:
        system_msg = (
            "Answer ONLY using the provided context. "
            "If the answer is not in the context, say honestly: "
            "'I don't have this information in my documents.'"
        )
        user_msg = f"Context:\n{context}\n\nQuestion: {question}"
    else:
        system_msg = "You are a helpful assistant. Answer briefly."
        user_msg = question

    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": user_msg},
    ]

    if API_BASE and API_KEY:
        # --- OpenAI-compatible API (Sarvam / OpenAI / Groq ...) ---
        resp = requests.post(
            f"{API_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={"model": API_MODEL, "messages": messages},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    else:
        # --- local Ollama ---
        resp = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "messages": messages, "stream": False},
            timeout=180,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]


# ===================== STEP 5: COMPARE =====================
def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "What is the annual leave policy?"

    print("=" * 70)
    print(f"QUESTION: {question}")
    print("=" * 70)

    # ---- build RAG parts first ----
    chunks = load_chunks(DATASET_FILE)
    collection = build_vector_store(chunks)

    # ---------------- MODE 1: WITHOUT RAG ----------------
    print("\n" + "-" * 70)
    print("MODE 1 — WITHOUT RAG  (LLM brain only, your data NOT given)")
    print("-" * 70)
    try:
        answer_no_rag = ask_llm(question)
        print(answer_no_rag)
    except requests.exceptions.ConnectionError:
        print("[!] Could not reach the LLM.")
        print("    -> Is Ollama running?   Try:  ollama pull llama3.2")
        print("    -> Or set LLM_API_BASE + LLM_API_KEY env vars.")
        return

    # ---------------- MODE 2: WITH RAG ----------------
    print("\n" + "-" * 70)
    print("MODE 2 — WITH RAG  (your dataset searched first, then given)")
    print("-" * 70)

    retrieved = retrieve(collection, question)
    print("[retrieved from YOUR dataset]")
    for i, chunk in enumerate(retrieved, 1):
        preview = chunk.replace("\n", " ")[:100]
        print(f"   {i}. {preview}...")
    print()

    context = "\n---\n".join(retrieved)
    answer_rag = ask_llm(question, context=context)
    print(answer_rag)

    # ---------------- FINAL NOTE ----------------
    print("\n" + "=" * 70)
    print("WHAT TO NOTICE")
    print("=" * 70)
    print("No-RAG mode: the LLM can only guess / use generic knowledge.")
    print("RAG   mode: the answer came from YOUR dataset chunks above.")
    print("The difference is biggest when your data is private/fictional")
    print("(like this sample company policy) — the LLM cannot know it!")


if __name__ == "__main__":
    main()

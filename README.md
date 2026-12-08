# RAG vs No-RAG — Starter Kit

The goal of this project: **ask the same prompt in two ways and see the difference with your own eyes.**

- **Mode 1 (No RAG):** the prompt goes directly to the LLM → it answers using only its training knowledge.
- **Mode 2 (RAG):** your dataset (Excel/JSON) is searched first → the relevant chunks are added to the prompt → the LLM answers using **your data**.

The key trick: `sample_dataset.json` contains a **fictional company policy** (Vishnu Tech Solutions — this company does not really exist). No LLM knows this data, so:

- **No-RAG mode** → the LLM guesses / hallucinates and gives a wrong answer
- **RAG mode** → the correct answer comes from your dataset

This is the clearest way to prove the real value of RAG.

For a full walkthrough of the code, the concepts used, architecture and data-flow diagrams, and interview preparation, see [`RAG_Starter_Kit_Guide.pdf`](RAG_Starter_Kit_Guide.pdf).

---

## Setup — step by step

### Step 1: Project folder + install

```bash
cd rag-starter-kit
python -m venv myenv
myenv\Scripts\activate        # Windows
source myenv/bin/activate     # Linux/Mac
pip install -r requirements.txt
```

On the first run, ChromaDB downloads its embedding model (~80 MB) — only once.

### Step 2: Choose an LLM (either one of the two)

**Option A — Ollama (free, local, private) — recommended:**

1. Install Ollama from https://ollama.com
2. In a terminal:
   ```bash
   ollama pull llama3.2
   ```
3. That's it — no API key needed. Your data never leaves your machine.

**Option B — Cloud API (OpenAI-compatible: Sarvam, OpenAI, Groq...):**

```bash
# Windows (PowerShell)
$env:LLM_API_BASE="https://api.sarvamai.com/v1"
$env:LLM_API_KEY="your-key-here"
$env:LLM_MODEL="model-name"

# Linux/Mac
export LLM_API_BASE="https://api.sarvamai.com/v1"
export LLM_API_KEY="your-key-here"
export LLM_MODEL="model-name"
```

⚠️ Never hardcode the key in the code — always use environment variables.

### Step 3: Run

```bash
python rag_demo.py "What is the work from home policy?"
python rag_demo.py "How much internet reimbursement can I claim?"
python rag_demo.py "Who founded the company?"
```

In the output you will see: first the Mode 1 answer (usually wrong / a guess), then in Mode 2 the retrieved chunks + the correct answer.

---

## How to use your own dataset

Change the `DATASET_FILE` variable at the top of `rag_demo.py`.

**JSON format** (`question`/`answer` keys or a `text` key):

```json
[
  {"question": "...", "answer": "..."},
  {"text": "Any free-text document can go here"}
]
```

**Excel format** — any columns are fine. Each row becomes one chunk:

| question | answer |
|---|---|
| What is X? | X is ... |

For example: `question` / `answer` columns, or `topic` / `details` columns — the script handles them all automatically.

After changing the dataset, delete the old `chroma_store` folder (or let the script rebuild it automatically).

---

## Experiments to try

1. **Ask new questions** — see which ones come out wrong in No-RAG and right in RAG
2. **Change the data** — your college notes, your business info, your favorite topic — put in anything
3. **Change `TOP_K`** — 1, 3, 5 — see how the number of retrieved chunks affects answer quality
4. **Ask general questions** ("What is Python?") — both modes will answer correctly; you'll understand that RAG is not needed for general knowledge

---

## Next steps (once this is working)

- Turn it into a web API with **FastAPI** (`POST /ask?rag=true|false`)
- Build a simple web UI with **Streamlit**
- Add **chunking** logic to handle large PDF documents (right now one row = one chunk; for PDFs, multiple paragraphs need to be split into chunks)
- Build the same flow more easily with **LangChain** — but understanding this "raw" version first is important

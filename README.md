# RAG vs No-RAG — Starter Kit

இந்த project-ன் கோட்கள்: **ஒரே prompt-ஐ இரண்டு விதமாக கேட்டு difference-ஐ உங்கள் கண்ணால் பார்க்கவேண்டும்.**

- **Mode 1 (No RAG):** Prompt directly LLM-க்கு மட்டும் போகும் → அது தன்னுடைய training knowledge மட்டும் வைத்து பதில் தரும்.
- **Mode 2 (RAG):** முதலில் உங்கள் dataset (Excel/JSON) search ஆகும் → தொடர்புள்ள chunks prompt-உடன் சேர்க்கப்படும் → LLM **உங்கள் data** வைத்து பதில் தரும்.

முக்கியமான trick: `sample_dataset.json`-ல் **fictional company policy** இருக்கிறது (Vishnu Tech Solutions — இந்த company உண்மையில் இல்லை). எந்த LLM-க்கும் இந்த data தெரியாது — அதனால்:

- **No-RAG mode** → LLM ஊகித்து / hallucinate பண்ணி தவறான பதில் தரும்
- **RAG mode** → உங்கள் dataset-ல் இருந்து சரியான பதில் வரும்

இதுதான் RAG-ன் உண்மையான value-ஐ நிரூபிக்கும் சிறந்த வழி.

---

## Setup — படிப்படியாக

### Step 1: Project folder + install

```bash
cd rag-starter-kit
python -m venv myenv
myenv\Scripts\activate        # Windows
source myenv/bin/activate     # Linux/Mac
pip install -r requirements.txt
```

முதல் run-ல் ChromaDB embedding model (~80 MB) download ஆகும் — ஒரு முறை மட்டும்.

### Step 2: LLM ஒன்றை தேர்ந்தெடுங்கள் (இரண்டில் ஏதாவது ஒன்று)

**Option A — Ollama (free, local, private) — recommended:**

1. https://ollama.com-இல் இருந்து Ollama-வை install செய்யுங்கள்
2. Terminal-ல்:
   ```bash
   ollama pull llama3.2
   ```
3. இத்தனைதான் — API key எதுவும் தேவையில்லை. உங்கள் data உங்கள் machine-ஐ விட்டு வெளியே போகாது.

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

⚠️ Key-ஐ code-ல் hardcode செய்யாதீர்கள் — எப்போதும் environment variable மட்டும்.

### Step 3: Run

```bash
python rag_demo.py "What is the work from home policy?"
python rag_demo.py "How much internet reimbursement can I claim?"
python rag_demo.py "Who founded the company?"
```

Output-ல் காண்பீர்கள்: முதலில் Mode 1 answer (பெரும்பாலும் தவறு / ஊகம்), பிறகு Mode 2-ல் retrieved chunks + சரியான answer.

---

## உங்கள் சொந்த dataset-ஐ மாற்றுவது எப்படி

`rag_demo.py` top-ல் `DATASET_FILE` variable-ஐ மாற்றுங்கள்.

**JSON format** (`question`/`answer` keys அல்லது `text` key):

```json
[
  {"question": "...", "answer": "..."},
  {"text": "எந்த free-text document-உம் இருக்கலாம்"}
]
```

**Excel format** — எந்த columns வேண்டுமாலும் பரவாயில்லை. ஒவ்வொரு row-உம் ஒரு chunk ஆக மாறும்:

| question | answer |
|---|---|
| What is X? | X is ... |

எ.கா: `question` / `answer` columns, அல்லது `topic` / `details` columns — script எல்லாவற்றையும் தானாக handle செய்யும்.

Dataset மாற்றியபின் பழைய `chroma_store` folder-ஐ delete செய்யுங்கள் (அல்லது script automatic-ஆ rebuild செய்யும்).

---

## என்ன experiment செய்யலாம்

1. **புதிய questions** கேளுங்கள் — எது No-RAG-ல் தவறாக வருகிறது, எது RAG-ல் சரி வருகிறது என்று பாருங்கள்
2. **உங்கள் data-வை மாற்றுங்கள்** — உங்கள் college notes, உங்கள் business info, உங்கள் favorite topic — எதுவும் போடுங்கள்
3. **`TOP_K`-ஐ மாற்றுங்கள்** — 1, 3, 5 — எத்தனை chunks retrieve செய்வது என்பது answer quality-ஐ எப்படி பாதிக்கிறது என பாருங்கள்
4. **General questions** கேளுங்கள் ("What is Python?") — இரண்டு mode-உம் சரி வரும்; RAG general knowledge-க்கு அவசியம் இல்லை என்பதை புரிந்துகொள்வீர்கள்

---

## அடுத்த கட்டம் (இது working ஆன பிறகு)

- **FastAPI** மூலம் இதை web API ஆக மாற்றுங்கள் (`POST /ask?rag=true|false`)
- **Streamlit** மூலம் simple web UI உருவாக்குங்கள்
- பெரிய PDF documents-ஐ handle செய்ய **chunking** logic சேர்க்கவும் (இப்போது ஒரு row = ஒரு chunk; PDF-க்கு பல paragraphs ஒரு chunk ஆக split செய்ய வேண்டும்)
- **LangChain** மூலம் இதே flow-ஐ இன்னும் எளிதாக build செய்யலாம் — ஆனால் முதலில் இந்த "raw" version-ஐ புரிந்துகொள்வது important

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

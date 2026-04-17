---
title: NEEPCO DOP RAG Chatbot
emoji: 🏭
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
license: mit
---

# NEEPCO DOP RAG Chatbot

A Retrieval-Augmented Generation chatbot for NEEPCO's Delegation of Power (DOP) policies.

## Stack
- **LLM**: Phi-3-mini-4k-instruct (GGUF Q4, CPU-only)
- **Vector DB**: ChromaDB (persistent)
- **Embeddings**: all-MiniLM-L6-v2
- **API**: FastAPI + Docker
- **Host**: Hugging Face Spaces (free tier)

## Usage

### Query
```bash
curl -X POST https://<your-space>.hf.space/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Who has the power to sanction leave beyond 30 days?"}'
```

### Re-index documents
```bash
curl -X POST https://<your-space>.hf.space/ingest \
  -H "Content-Type: application/json" \
  -d '{"secret": "your-ingest-secret"}'
```

## Source Document
`data/docs/DOP_2022_As_on_30-05-2022.pdf` — NEEPCO Delegation of Powers (Revised 2022, last modified 30-05-2022). 70 pages covering:
- Guidelines for exercising DOP
- Policy Guidelines of Financial Concurrence
- Powers delegated to CMD (Annex A exclusions)
- Section I: Works & Procurement Powers
- Section II: Personnel Powers
- Section III: Administrative Powers
- Section IV: Financial Powers to F&A Wing

## Adding More Documents
Place PDF or TXT files in `data/docs/` and rebuild the Docker image,
or call `/ingest` endpoint at runtime.

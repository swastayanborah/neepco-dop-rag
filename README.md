---
title: NEEPCO DOP RAG Chatbot
emoji: 🏭
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
license: mit
---

<div align="center">

# 🏭 NEEPCO DOP Assistant

### AI-Powered Policy Chatbot for Delegation of Powers

[![Live Demo](https://img.shields.io/badge/🤗%20Live%20Demo-Hugging%20Face-yellow)](https://huggingface.co/spaces/SwastayanB/neepco-dop-rag)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-teal.svg)](https://fastapi.tiangolo.com)

*Instant, accurate answers from NEEPCO's Delegation of Power policy documents — powered by AI.*

</div>

---

## 📌 What Is This?

The **NEEPCO DOP Assistant** is an AI chatbot that lets any NEEPCO employee ask plain-language questions about the **Delegation of Powers (DOP) policy** and get instant, accurate answers — with references to the exact policy section.

Instead of manually searching through 70 pages of DOP tables, an employee can simply ask:

> *"Who can approve a procurement worth ₹8 crores?"*
> *"What is the financial limit for a DGM to award a contract?"*
> *"Who sanctions leave beyond 30 days?"*

And receive a precise, grounded answer in seconds.

---

## 🎯 Business Value

| Problem | Solution |
|---|---|
| Employees waste time searching DOP manually | Instant natural language search |
| Risk of misinterpreting policy tables | AI answers grounded in actual document |
| Policy clarifications require escalation | Self-service 24/7 chatbot |
| New employees unfamiliar with DOP structure | Guided, conversational policy lookup |

---

## 🖥️ Live Demo

🔗 **[https://huggingface.co/spaces/SwastayanB/neepco-dop-rag](https://huggingface.co/spaces/SwastayanB/neepco-dop-rag)**

> ⚠️ First load may take 1–2 minutes. Subsequent queries take 20–40 seconds on free CPU tier.

---

## ⚙️ How It Works

```
User Question
     │
     ▼
 FastAPI Server
     │
     ▼
 Embed Question ──► ChromaDB Vector Search ──► Top Matching DOP Sections
                                                          │
                                                          ▼
                                               Phi-3-mini LLM (CPU)
                                                          │
                                                          ▼
                                              Answer + Source Reference
```

1. **User asks** a question via the chat interface
2. **Question is embedded** into a vector using `all-MiniLM-L6-v2`
3. **ChromaDB searches** the indexed DOP document for the most relevant passages
4. **Phi-3-mini LLM** reads those passages and generates a grounded answer
5. **Answer is returned** with source references so the user can verify

---

## 📂 Project Structure

```
neepco-rag/
│
├── app/
│   ├── main.py                ← FastAPI routes & API endpoints
│   ├── rag_pipeline.py        ← Core AI pipeline (embed → retrieve → generate)
│   ├── document_processor.py  ← PDF/TXT chunking & cleaning
│   └── config.py              ← All settings via environment variables
│
├── frontend/
│   └── index.html             ← Chat UI (dark industrial theme)
│
├── data/
│   └── docs/
│       └── DOP_2022_As_on_30-05-2022.pdf   ← Source policy document
│
├── scripts/
│   ├── download_model.sh      ← Download Phi-3-mini or Gemma-2B
│   └── run_local.sh           ← Run locally for development
│
├── Dockerfile                 ← Production container (HF Spaces ready)
├── requirements.txt           ← Python dependencies
└── .env.example               ← Environment variable template
```

---

## 🧠 Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| **LLM** | Phi-3-mini-4k (GGUF Q4) | Answer generation — CPU only, no GPU needed |
| **Embeddings** | all-MiniLM-L6-v2 | Convert text to searchable vectors |
| **Vector Database** | ChromaDB | Semantic search over DOP chunks |
| **API Framework** | FastAPI | REST endpoints, health checks |
| **Containerization** | Docker | Consistent deployment anywhere |
| **Hosting** | Hugging Face Spaces | Free-tier cloud deployment |

---

## 📋 Source Document Coverage

`DOP_2022_As_on_30-05-2022.pdf` — NEEPCO Delegation of Powers, Revised 2022 (70 pages)

| Section | Coverage |
|---|---|
| Guidelines | Rules for exercising delegation, emergency powers, financial concurrence |
| Annex A | Powers excluded from CMD — Board/Govt approval required |
| Section I | Works & Procurement Powers (D(T), ED, CGM/GM, DGM, Sr. Manager) |
| Section II | Personnel Powers — recruitment, transfer, resignation, promotion |
| Section III | Administrative Powers — land, vehicles, IT, hospitality, legal |
| Section IV | Financial Powers to F&A Wing — bill passing, bank operations |

---

## 🚀 API Reference

### Query the chatbot
```bash
POST /query
Content-Type: application/json

{
  "question": "Who can sanction leave beyond 30 days?",
  "top_k": 2,
  "temperature": 0.1
}
```

**Response:**
```json
{
  "answer": "According to Section II of the DOP...",
  "sources": [{ "text": "...", "source": "DOP_2022.pdf", "score": 0.91 }],
  "latency_ms": 24500,
  "model": "Phi-3-mini-4k-instruct"
}
```

### Health check
```bash
GET /health
```

### Re-index documents
```bash
POST /ingest
Content-Type: application/json

{ "secret": "your-ingest-secret" }
```

---

## 🛠️ Run Locally

```bash
# 1. Clone repo
git clone https://github.com/SwastayanB/neepco-dop-rag.git
cd neepco-dop-rag

# 2. Download model
bash scripts/download_model.sh phi3

# 3. Set up environment
cp .env.example .env

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run
bash scripts/run_local.sh

# Open: http://localhost:7860
```

---

## 🔧 Configuration

All settings via `.env` file:

| Variable | Default | Description |
|---|---|---|
| `MODEL_PATH` | `./models/Phi-3-mini...` | Path to GGUF model file |
| `N_CTX` | `3072` | LLM context window size |
| `MAX_NEW_TOKENS` | `256` | Max tokens in response |
| `CHUNK_SIZE` | `256` | DOP document chunk size |
| `TOP_K` | `2` | Number of DOP passages retrieved |
| `INGEST_SECRET` | `change-me` | Secret key for `/ingest` endpoint |

---

## 🗺️ Roadmap

- [ ] Hybrid search (vector + keyword BM25) for better retrieval
- [ ] Reranking layer (CrossEncoder) for more accurate results
- [ ] Multi-document support (multiple policy PDFs)
- [ ] Response confidence score
- [ ] Feedback system (👍/👎) for continuous improvement
- [ ] GPU support for faster inference

---

## 👤 Author

**Swastayan B**
Built for NEEPCO — North Eastern Electric Power Corporation Limited

---

<div align="center">

*Built with ❤️ for faster, smarter policy access at NEEPCO*

</div>

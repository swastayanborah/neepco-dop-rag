"""
NEEPCO DOP RAG Chatbot — FastAPI Backend
Model: Phi-3-mini-4k-instruct (GGUF, CPU-only)
Vector Store: ChromaDB
"""

import os
import time
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.rag_pipeline import RAGPipeline
from app.config import Settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

settings = Settings()
pipeline: Optional[RAGPipeline] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline
    logger.info("Loading RAG pipeline...")
    pipeline = RAGPipeline(settings)
    pipeline.load()
    logger.info("Pipeline ready.")
    yield
    logger.info("Shutting down.")


app = FastAPI(
    title="NEEPCO DOP RAG API",
    description="Delegation of Power policy chatbot powered by Phi-3-mini + ChromaDB",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schemas ──────────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=512)
    top_k: int = Field(default=4, ge=1, le=8)
    temperature: float = Field(default=0.1, ge=0.0, le=1.0)


class SourceChunk(BaseModel):
    text: str
    source: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    latency_ms: int
    model: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    doc_count: int
    version: str


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root():
    return FileResponse("frontend/index.html")


@app.get("/health", response_model=HealthResponse)
async def health():
    if pipeline is None:
        raise HTTPException(503, "Pipeline not initialized")
    return HealthResponse(
        status="ok",
        model_loaded=pipeline.model_loaded,
        doc_count=pipeline.doc_count(),
        version="2.0.0",
    )


@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    if pipeline is None or not pipeline.model_loaded:
        raise HTTPException(503, "Model not loaded yet. Try again shortly.")

    t0 = time.time()
    try:
        answer, sources = pipeline.query(
            question=req.question,
            top_k=req.top_k,
            temperature=req.temperature,
        )
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(500, f"Inference error: {str(e)}")

    latency = int((time.time() - t0) * 1000)
    logger.info(f"Query answered in {latency}ms")

    return QueryResponse(
        answer=answer,
        sources=[SourceChunk(**s) for s in sources],
        latency_ms=latency,
        model=settings.model_name,
    )


@app.post("/ingest")
async def ingest(request: Request):
    """Re-index documents from /data/docs folder."""
    if pipeline is None:
        raise HTTPException(503, "Pipeline not ready")
    body = await request.json()
    secret = body.get("secret", "")
    if secret != settings.ingest_secret:
        raise HTTPException(403, "Invalid secret")
    count = pipeline.ingest_documents()
    return {"indexed": count, "status": "ok"}

"""
RAG Pipeline
- Embedding: sentence-transformers/all-MiniLM-L6-v2
- Vector store: ChromaDB (persistent)
- LLM: Phi-3-mini-4k-instruct Q4 GGUF via llama-cpp-python
- Retrieval: cosine similarity, top-k with MMR-style dedup
"""

import os
import glob
import logging
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from llama_cpp import Llama

from app.config import Settings
from app.document_processor import DocumentProcessor

logger = logging.getLogger(__name__)


PHI3_SYSTEM = (
    "You are a helpful assistant for NEEPCO (North Eastern Electric Power Corporation). "
    "Answer questions about the Delegation of Power (DOP) policies strictly based on the "
    "provided context. If the answer is not in the context, say so clearly. "
    "Be concise, factual, and cite the relevant section when possible."
)

PHI3_TEMPLATE = (
    "<|system|>\n{system}<|end|>\n"
    "<|user|>\n"
    "Context from NEEPCO DOP policy documents:\n"
    "---\n{context}\n---\n\n"
    "Question: {question}<|end|>\n"
    "<|assistant|>\n"
)


class RAGPipeline:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model_loaded = False
        self._llm: Optional[Llama] = None
        self._embedder: Optional[SentenceTransformer] = None
        self._collection = None

    # ── Setup ─────────────────────────────────────────────────────────────

    def load(self):
        logger.info("Loading embedding model...")
        self._embedder = SentenceTransformer(self.settings.embedding_model)

        logger.info("Connecting to ChromaDB...")
        client = chromadb.PersistentClient(
            path=self.settings.chroma_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = client.get_or_create_collection(
            name=self.settings.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        if self._collection.count() == 0:
            logger.info("No documents found — running initial ingestion...")
            self.ingest_documents()

        logger.info(f"Loading LLM from {self.settings.model_path}...")
        if not Path(self.settings.model_path).exists():
            raise FileNotFoundError(
                f"Model not found at {self.settings.model_path}. "
                "Run scripts/download_model.sh first."
            )
        self._llm = Llama(
            model_path=self.settings.model_path,
            n_ctx=self.settings.n_ctx,
            n_threads=self.settings.n_threads,
            n_gpu_layers=0,  # CPU only
            verbose=False,
        )
        self.model_loaded = True
        logger.info("RAG pipeline ready.")

    # ── Ingestion ─────────────────────────────────────────────────────────

    def ingest_documents(self) -> int:
        processor = DocumentProcessor(
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
        )
        docs_path = Path(self.settings.docs_path)
        files = list(docs_path.glob("**/*.pdf")) + list(docs_path.glob("**/*.txt"))

        if not files:
            logger.warning(f"No documents found in {docs_path}")
            return 0

        all_chunks, all_ids, all_metas = [], [], []
        for f in files:
            chunks = processor.process(f)
            for i, chunk in enumerate(chunks):
                cid = f"{f.stem}_{i}"
                all_chunks.append(chunk["text"])
                all_ids.append(cid)
                all_metas.append({"source": f.name, "chunk": i})

        if not all_chunks:
            return 0

        logger.info(f"Embedding {len(all_chunks)} chunks...")
        embeddings = self._embedder.encode(all_chunks, show_progress_bar=True).tolist()

        # Upsert in batches of 100
        batch = 100
        for i in range(0, len(all_chunks), batch):
            self._collection.upsert(
                documents=all_chunks[i:i+batch],
                embeddings=embeddings[i:i+batch],
                ids=all_ids[i:i+batch],
                metadatas=all_metas[i:i+batch],
            )

        logger.info(f"Indexed {len(all_chunks)} chunks from {len(files)} files.")
        return len(all_chunks)

    # ── Query ─────────────────────────────────────────────────────────────

    def query(self, question: str, top_k: int = 4, temperature: float = 0.1):
        # 1. Embed question
        q_embedding = self._embedder.encode([question]).tolist()

        # 2. Retrieve
        results = self._collection.query(
            query_embeddings=q_embedding,
            n_results=min(top_k, self._collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results["distances"][0]

        if not docs:
            return "No relevant policy documents found.", []

        # 3. Deduplicate near-identical chunks (MMR-lite)
        seen, unique_docs, unique_metas, unique_scores = set(), [], [], []
        for doc, meta, dist in zip(docs, metas, distances):
            key = doc[:80]
            if key not in seen:
                seen.add(key)
                unique_docs.append(doc)
                unique_metas.append(meta)
                unique_scores.append(round(1 - dist, 4))

        context = "\n\n".join(
            f"[{m['source']}]\n{d}" for d, m in zip(unique_docs, unique_metas)
        )

        # 4. Build prompt
        prompt = PHI3_TEMPLATE.format(
            system=PHI3_SYSTEM,
            context=context,
            question=question,
        )

        # 5. Generate
        output = self._llm(
            prompt,
            max_tokens=self.settings.max_new_tokens,
            temperature=temperature,
            top_p=0.9,
            repeat_penalty=1.1,
            stop=["<|end|>", "<|user|>", "<|system|>"],
        )
        answer = output["choices"][0]["text"].strip()

        sources = [
            {"text": d[:300], "source": m["source"], "score": s}
            for d, m, s in zip(unique_docs, unique_metas, unique_scores)
        ]

        return answer, sources

    # ── Utils ─────────────────────────────────────────────────────────────

    def doc_count(self) -> int:
        if self._collection is None:
            return 0
        return self._collection.count()

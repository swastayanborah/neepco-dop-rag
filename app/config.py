from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Model
    model_path: str = "./models/Phi-3-mini-4k-instruct-q4.gguf"
    model_name: str = "Phi-3-mini-4k-instruct"
    n_ctx: int = 4096
    n_threads: int = 4
    max_new_tokens: int = 512

    # ChromaDB
    chroma_path: str = "./data/chroma_db"
    collection_name: str = "neepco_dop"

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"

    # Docs
    docs_path: str = "./data/docs"
    chunk_size: int = 512
    chunk_overlap: int = 64

    # Security
    ingest_secret: str = "change-me-in-production"

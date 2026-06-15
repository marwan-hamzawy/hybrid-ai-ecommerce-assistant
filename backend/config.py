from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent
ENV_PATH = BACKEND_DIR / ".env"


def load_backend_env(path: Path = ENV_PATH) -> None:
    """Load backend/.env without adding an extra runtime dependency."""
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class BackendSettings:
    qdrant_url: str
    qdrant_api_key: str
    qdrant_collection_name: str
    groq_api_key: str
    groq_model: str
    embedding_model_name: str
    max_trials: int = 2
    retriever_mode: str = "hnsw"
    hnsw_ef: int | None = 128
    rrf_k: int = 60
    search_limit_multiplier: int = 5


def get_settings() -> BackendSettings:
    load_backend_env()
    return BackendSettings(
        qdrant_url=os.environ.get("QDRANT_URL", ""),
        qdrant_api_key=os.environ.get("QDRANT_API_KEY", ""),
        qdrant_collection_name=os.environ.get("QDRANT_COLLECTION_NAME", "products"),
        groq_api_key=os.environ.get("GROQ_API_KEY", ""),
        groq_model=os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant"),
        embedding_model_name=os.environ.get("EMBED_MODEL_NAME", "BAAI/bge-small-en-v1.5"),
        max_trials=int(os.environ.get("MAX_TRIALS", "2")),
        retriever_mode=os.environ.get("RETRIEVER_MODE", "hnsw"),
        hnsw_ef=None if os.environ.get("HNSW_EF", "128").lower() == "none" else int(os.environ.get("HNSW_EF", "128")),
        rrf_k=int(os.environ.get("RRF_K", "60")),
        search_limit_multiplier=int(os.environ.get("SEARCH_LIMIT_MULTIPLIER", "5")),
    )

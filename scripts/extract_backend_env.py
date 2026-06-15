import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "01_ecommerce_ai_assistant_retriever_agent_evaluation.ipynb"
ENV_FILE = ROOT / "backend" / ".env"


def read_value(source: str, name: str) -> str:
    match = re.search(r"^\s*" + re.escape(name) + r'\s*=\s*"([^"]*)"', source, re.MULTILINE)
    return match.group(1) if match else ""


notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
setup_source = "".join(notebook["cells"][2]["source"])

values = {
    "QDRANT_URL": read_value(setup_source, "QDRANT_URL"),
    "QDRANT_API_KEY": read_value(setup_source, "QDRANT_API_KEY"),
    "QDRANT_COLLECTION_NAME": read_value(setup_source, "COLLECTION_NAME"),
    "GROQ_API_KEY": read_value(setup_source, "GROQ_API_KEY"),
    "GROQ_MODEL": read_value(setup_source, "GROQ_MODEL"),
    "EMBED_MODEL_NAME": read_value(setup_source, "EMBED_MODEL_NAME"),
    "MAX_TRIALS": "2",
    "RETRIEVER_MODE": "hnsw",
    "HNSW_EF": "128",
    "RRF_K": "60",
    "SEARCH_LIMIT_MULTIPLIER": "5",
}

ENV_FILE.write_text("\n".join(f"{key}={value}" for key, value in values.items()) + "\n", encoding="utf-8")
print("backend/.env refreshed")

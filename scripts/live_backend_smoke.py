from __future__ import annotations

import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.config import get_settings
from backend.services import notebook_pipeline
from backend.services.quick_rag_service import QuickRAGService


def main() -> int:
    settings = get_settings()
    print(
        {
            "qdrant_url_present": bool(settings.qdrant_url),
            "qdrant_key_present": bool(settings.qdrant_api_key),
            "collection": settings.qdrant_collection_name,
            "groq_key_present": bool(settings.groq_api_key),
            "groq_model": settings.groq_model,
            "embedding_model": settings.embedding_model_name,
        }
    )

    start = time.perf_counter()
    runtime_one = notebook_pipeline.initialize_pipeline(settings)
    runtime_two = notebook_pipeline.initialize_pipeline(settings)
    print({"pipeline_singleton": runtime_one is runtime_two, "init_seconds": round(time.perf_counter() - start, 2)})

    collection = runtime_one.client.get_collection(settings.qdrant_collection_name)
    print({"qdrant_points": collection.points_count})

    vector = runtime_one.st_model.encode("healthy cereal", normalize_embeddings=True)
    print({"embedding_dimensions": len(vector)})

    groq_response = runtime_one.llm.invoke("Reply with exactly: ok")
    print({"groq_response": groq_response.content})

    quick = QuickRAGService()
    result = quick.recommend("recommend cereal", top_k=2)
    print({"quick_products": len(result.products), "quick_answer_preview": result.answer[:120]})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print({"error_type": type(exc).__name__, "error": str(exc)}, file=sys.stderr)
        raise

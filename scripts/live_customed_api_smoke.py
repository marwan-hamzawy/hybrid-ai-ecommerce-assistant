from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from backend.main import app


def main() -> int:
    with TestClient(app) as client:
        health = client.get("/api/health")
        print({"health_status": health.status_code, "health": health.json()})

        response = client.post(
            "/api/chat/custom",
            json={
                "session_id": "live-customed-smoke",
                "message": "healthy cereal",
                "constraints": ["low sugar"],
            },
        )
        data = response.json()
        print(
            {
                "custom_status": response.status_code,
                "answer_preview": str(data.get("answer", ""))[:160],
                "products": data.get("products", []),
            }
        )

        if response.status_code != 200:
            return 1
        if len(data.get("products", [])) > 2:
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

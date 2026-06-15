from __future__ import annotations

from typing import Any

from backend.models.schemas import ModeResult, ProductSummary
from backend.services.notebook_pipeline import (
    HealthAgentRunner,
    _product_matches_constraints,
    initialize_pipeline,
    smart_retrieve,
)


FRONTEND_CONSTRAINT_MAP = {
    "high protein": "high protein",
    "low fat": "low fat",
    "low sugar": "low sugar",
    "gluten-free": "gluten-free",
    "vegan": "vegan",
    "nut-free": "nut-free",
    "high calcium": "high calcium",
}


def map_frontend_constraints(selected: list[str] | None) -> list[str]:
    selected = selected or []
    return [FRONTEND_CONSTRAINT_MAP[item] for item in selected if item in FRONTEND_CONSTRAINT_MAP]


def clean_product_summary(product: dict[str, Any]) -> ProductSummary:
    brand = product.get("brand")
    if brand in (None, "", "N/A", "None", "null"):
        brand = None
    return ProductSummary(
        product_name=product.get("product_name", "Unknown"),
        brand=brand,
        stable_id=product.get("stable_id"),
        payload=product.get("payload", {}),
    )


class CustomAgentService:
    """Customed mode wrapper around the notebook's full agentic pipeline."""

    def __init__(self, runner: HealthAgentRunner | None = None):
        initialize_pipeline()
        self.runner = runner or HealthAgentRunner()

    def recommend(self, message: str, selected_constraints: list[str] | None = None) -> ModeResult:
        constraints = map_frontend_constraints(selected_constraints)
        result = self.runner.run(message, health_constraints=constraints, verbose=False)
        products = self.valid_products_for_query(message, constraints, limit=2)
        return ModeResult(answer=result["answer"], products=products, raw=result)

    @staticmethod
    def valid_products_for_query(message: str, constraints: list[str], limit: int = 2) -> list[ProductSummary]:
        candidates = smart_retrieve(message, constraints=constraints, top_k=10)
        valid = [product for product in candidates if _product_matches_constraints(product, constraints)]
        return [clean_product_summary(product) for product in valid[:limit]]

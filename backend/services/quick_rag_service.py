from __future__ import annotations

from backend.models.schemas import ModeResult
from backend.services.custom_agent_service import clean_product_summary
from backend.services.notebook_pipeline import initialize_pipeline, smart_retrieve


NUTRITION_TERMS = {
    "nutrient",
    "nutrition",
    "calorie",
    "calories",
    "protein",
    "fat",
    "sugar",
    "sodium",
    "salt",
    "carbohydrate",
    "carbohydrates",
    "ingredient",
    "ingredients",
}

NUTRITION_REDIRECT_MESSAGE = "Customed mode can assist you with nutritional information about the products you want."


class QuickRAGService:
    """3al Tayer mode: simple notebook RAG, no agent graph."""

    def __init__(self):
        self.runtime = initialize_pipeline()

    @staticmethod
    def is_nutrition_request(message: str) -> bool:
        lowered = message.lower()
        return any(term in lowered for term in NUTRITION_TERMS)

    def recommend(self, message: str, top_k: int = 2) -> ModeResult:
        if self.is_nutrition_request(message):
            return ModeResult(answer=NUTRITION_REDIRECT_MESSAGE, products=[])

        products = smart_retrieve(message, constraints=[], top_k=top_k, runtime=self.runtime)
        summaries = [clean_product_summary(product) for product in products[:top_k]]
        product_lines = [
            f"- {item.product_name}" + (f" ({item.brand})" if item.brand else "")
            for item in summaries
        ]
        answer = "Here are the closest products:\n" + "\n".join(product_lines) if product_lines else "No products found. Try a broader query."
        return ModeResult(answer=answer, products=summaries, raw={"products_fetched": len(products)})

from __future__ import annotations

import re
from typing import Any

from backend.models.schemas import ModeResult, ProductSummary
from backend.services.conversation_memory import ConversationMemory
from backend.services.notebook_pipeline import (
    HealthAgentRunner,
    NUTRIENT_FIELD_MAP,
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

NUTRIENT_NAME_TO_PAYLOAD_FIELD = {
    "calories": "energy-kcal_100g",
    "calorie": "energy-kcal_100g",
    "energy": "energy-kcal_100g",
    "protein": "proteins_100g",
    "proteins": "proteins_100g",
    "fat": "fat_100g",
    "sugar": "sugars_100g",
    "sugars": "sugars_100g",
    "sodium": "sodium_100g",
    "salt": "salt_100g",
    "carbohydrate": "carbohydrates_100g",
    "carbohydrates": "carbohydrates_100g",
    "carbs": "carbohydrates_100g",
    "fiber": "fiber_100g",
    "fibre": "fiber_100g",
    "calcium": "calcium_100g",
    "iron": "iron_100g",
    "potassium": "potassium_100g",
    "magnesium": "magnesium_100g",
    "zinc": "zinc_100g",
    "vitamin c": "vitamin-c_100g",
    "vitamin b12": "vitamin-b12_100g",
}

NO_NUTRITION_INFO = "No additional nutritional information about the product."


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

    def __init__(self, runner: HealthAgentRunner | None = None, memory: ConversationMemory | None = None):
        initialize_pipeline()
        self.runner = runner or HealthAgentRunner()
        self.memory = memory or ConversationMemory()

    def handle_message(self, session_id: str, message: str, selected_constraints: list[str] | None = None) -> ModeResult:
        session = self.memory.get_or_create(session_id=session_id, mode="custom")
        constraints = map_frontend_constraints(selected_constraints)

        if self._is_nutrition_follow_up(message) and session.last_recommended_products:
            result = self.answer_from_memory_payload(message, session.last_recommended_products)
        else:
            result = self.recommend(message, selected_constraints)
            session.selected_constraints = constraints
            session.last_recommended_products = [
                {
                    "product_name": product.product_name,
                    "brand": product.brand,
                    "stable_id": product.stable_id,
                    "payload": product.payload,
                }
                for product in result.products
            ]
            session.nutritional_payload = {
                str(product.stable_id or product.product_name): product.payload for product in result.products
            }

        session.messages.extend(
            [
                {"role": "user", "content": message},
                {"role": "assistant", "content": result.answer},
            ]
        )
        session.messages = session.messages[-12:]
        return result

    def recommend(self, message: str, selected_constraints: list[str] | None = None) -> ModeResult:
        constraints = map_frontend_constraints(selected_constraints)
        result = self.runner.run(message, health_constraints=constraints, verbose=False)
        products = self.valid_products_for_query(message, constraints, limit=2)
        answer = self._format_recommendation_answer(result["answer"], products)
        return ModeResult(answer=answer, products=products, raw=result)

    @staticmethod
    def valid_products_for_query(message: str, constraints: list[str], limit: int = 2) -> list[ProductSummary]:
        candidates = smart_retrieve(message, constraints=constraints, top_k=10)
        valid = [product for product in candidates if _product_matches_constraints(product, constraints)]
        return [clean_product_summary(product) for product in valid[:limit]]

    @staticmethod
    def _format_recommendation_answer(agent_answer: str, products: list[ProductSummary]) -> str:
        if not products:
            return "I could not find products that satisfy the selected constraints."

        lines = ["Recommended products:"]
        for product in products:
            label = product.product_name
            if product.brand:
                label += f" ({product.brand})"
            lines.append(f"- {label}")

        if agent_answer and agent_answer != "No answer generated.":
            lines.append("")
            lines.append(agent_answer)
        return "\n".join(lines)

    @staticmethod
    def _is_nutrition_follow_up(message: str) -> bool:
        text = message.lower()
        return any(keyword in text for keyword in NUTRIENT_NAME_TO_PAYLOAD_FIELD)

    def answer_from_memory_payload(self, message: str, remembered_products: list[dict[str, Any]]) -> ModeResult:
        mentioned_product = self._resolve_product_reference(message, remembered_products)
        if mentioned_product is None:
            return ModeResult(answer="Which product do you mean?", products=[])

        field = self._resolve_nutrient_field(message)
        payload = mentioned_product.get("payload", {}) or {}

        if not field:
            nutrition_items = self._available_nutrition_items(payload)
            if not nutrition_items:
                return ModeResult(answer=NO_NUTRITION_INFO, products=[])
            answer = "\n".join(f"{key}: {value}" for key, value in nutrition_items)
            return ModeResult(answer=answer, products=[])

        value = payload.get(field)
        if value in (None, ""):
            return ModeResult(answer=NO_NUTRITION_INFO, products=[])

        return ModeResult(answer=f"{field}: {value}", products=[])

    @staticmethod
    def _resolve_nutrient_field(message: str) -> str | None:
        lowered = message.lower()
        for keyword, field in NUTRIENT_NAME_TO_PAYLOAD_FIELD.items():
            if keyword in lowered:
                return field
        for keyword, field in NUTRIENT_FIELD_MAP.items():
            if keyword in lowered:
                return field
        return None

    @staticmethod
    def _resolve_product_reference(message: str, products: list[dict[str, Any]]) -> dict[str, Any] | None:
        if len(products) == 1:
            return products[0]

        lowered = re.sub(r"\s+", " ", message.lower())
        for product in products:
            name = str(product.get("product_name", "")).lower()
            brand = str(product.get("brand") or "").lower()
            if name and name in lowered:
                return product
            if brand and brand in lowered:
                return product
        return None

    @staticmethod
    def _available_nutrition_items(payload: dict[str, Any]) -> list[tuple[str, Any]]:
        items = []
        for field in sorted(set(NUTRIENT_NAME_TO_PAYLOAD_FIELD.values())):
            value = payload.get(field)
            if value not in (None, ""):
                items.append((field, value))
        return items

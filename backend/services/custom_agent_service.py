from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from backend.models.schemas import ModeResult, ProductSummary
from backend.services.conversation_memory import ConversationMemory, ConversationSession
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

WRITTEN_CONSTRAINT_PATTERNS = [
    (re.compile(r"\b(high|rich in|good source of|packed with)\s+proteins?\b"), "high protein"),
    (re.compile(r"\blow\s+fat\b"), "low fat"),
    (re.compile(r"\blow\s+sugars?\b"), "low sugar"),
    (re.compile(r"\b(high|rich in|good source of|packed with)\s+fib(?:er|re)\b"), "high fiber"),
    (re.compile(r"\b(high|rich in|good source of|packed with)\s+calcium\b"), "high calcium"),
    (re.compile(r"\b(high|rich in|good source of|packed with)\s+magnesium\b"), "high magnesium"),
    (re.compile(r"\b(high|rich in|good source of|packed with)\s+zinc\b"), "high zinc"),
    (re.compile(r"\bgluten[-\s]?free\b"), "gluten-free"),
    (re.compile(r"\bvegan\b"), "vegan"),
    (re.compile(r"\bnut[-\s]?free\b"), "nut-free"),
]

NEW_SEARCH_PHRASES = (
    "give me",
    "i want",
    "i need",
    "need",
    "want",
    "recommend",
    "suggest",
    "find",
    "search",
    "show me",
    "looking for",
)

PRODUCT_CATEGORY_TERMS = (
    "snack",
    "snacks",
    "cereal",
    "cereals",
    "popcorn",
    "granola",
    "chips",
    "chip",
    "bar",
    "bars",
    "biscuit",
    "biscuits",
    "cookie",
    "cookies",
    "chocolate",
    "yogurt",
    "yoghurt",
    "milk",
    "bread",
    "toast",
    "drink",
    "drinks",
    "juice",
    "pasta",
    "rice",
    "kaito",
    "gym",
)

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
AMBIGUOUS_PRODUCT = "Which product do you mean?"


@dataclass
class ProductReference:
    product: dict[str, Any] | None
    is_ambiguous: bool = False


def map_frontend_constraints(selected: list[str] | None) -> list[str]:
    selected = selected or []
    return [FRONTEND_CONSTRAINT_MAP[item] for item in selected if item in FRONTEND_CONSTRAINT_MAP]


def extract_written_constraints(message: str) -> list[str]:
    lowered = message.lower()
    constraints = []
    for pattern, constraint in WRITTEN_CONSTRAINT_PATTERNS:
        if pattern.search(lowered) and constraint not in constraints:
            constraints.append(constraint)
    return constraints


def merge_constraints(*constraint_groups: list[str]) -> list[str]:
    merged = []
    for group in constraint_groups:
        for constraint in group:
            if constraint not in merged:
                merged.append(constraint)
    return merged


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
        constraints = self.constraints_for_request(message, selected_constraints)

        memory_result = None if self._is_new_product_search(message, session) else self._answer_from_memory_if_applicable(message, session)
        if memory_result is not None:
            result = memory_result
        else:
            result = self.recommend(message, selected_constraints)
            session.selected_constraints = constraints
            session.pending_nutrient_field = None
            session.last_recommended_products = [
                {
                    "product_name": product.product_name,
                    "brand": product.brand,
                    "stable_id": product.stable_id,
                    "payload": product.payload,
                }
                for product in result.products
            ]
            session.discussed_product_id = self._product_memory_id(session.last_recommended_products[0]) if len(session.last_recommended_products) == 1 else None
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
        constraints = self.constraints_for_request(message, selected_constraints)
        result = self.runner.run(message, health_constraints=constraints, verbose=False)
        products = self.valid_products_for_query(message, constraints, limit=2)
        answer = self._format_recommendation_answer(products)
        return ModeResult(answer=answer, products=products, raw=result)

    @staticmethod
    def constraints_for_request(message: str, selected_constraints: list[str] | None = None) -> list[str]:
        return merge_constraints(map_frontend_constraints(selected_constraints), extract_written_constraints(message))

    @staticmethod
    def valid_products_for_query(message: str, constraints: list[str], limit: int = 2) -> list[ProductSummary]:
        candidates = smart_retrieve(message, constraints=constraints, top_k=10)
        valid = [product for product in candidates if _product_matches_constraints(product, constraints)]
        return [clean_product_summary(product) for product in valid[:limit]]

    @staticmethod
    def _format_recommendation_answer(products: list[ProductSummary]) -> str:
        if not products:
            return "I could not find products that satisfy the selected constraints."

        lines = ["Recommended products:"]
        for product in products:
            label = product.product_name
            if product.brand:
                label += f" ({product.brand})"
            lines.append(f"- {label}")
        return "\n".join(lines)

    @staticmethod
    def _is_nutrition_follow_up(message: str) -> bool:
        text = message.lower()
        return any(keyword in text for keyword in NUTRIENT_NAME_TO_PAYLOAD_FIELD) or any(
            phrase in text for phrase in ("nutrition", "nutritional", "nutrient")
        )

    def _answer_from_memory_if_applicable(self, message: str, session: ConversationSession) -> ModeResult | None:
        products = session.last_recommended_products
        if not products:
            return None

        field = self._resolve_nutrient_field(message)
        reference = self._resolve_product_reference(message, products, session.discussed_product_id)
        has_reference = self._has_product_reference(message)
        is_nutrition_follow_up = self._is_nutrition_follow_up(message)

        if reference.product is not None:
            session.discussed_product_id = self._product_memory_id(reference.product)
            if field:
                session.pending_nutrient_field = None
                return self._answer_nutrient_for_product(reference.product, field)
            if session.pending_nutrient_field:
                field = session.pending_nutrient_field
                session.pending_nutrient_field = None
                return self._answer_nutrient_for_product(reference.product, field)
            if is_nutrition_follow_up:
                return ModeResult(answer="Which nutrient do you want to know about?", products=[])
            return ModeResult(answer=f"Selected product: {self._product_label(reference.product)}", products=[])

        if reference.is_ambiguous:
            if field:
                session.pending_nutrient_field = field
            return ModeResult(answer=AMBIGUOUS_PRODUCT, products=[])

        if field and is_nutrition_follow_up:
            if len(products) == 1:
                session.discussed_product_id = self._product_memory_id(products[0])
                session.pending_nutrient_field = None
                return self._answer_nutrient_for_product(products[0], field)
            session.pending_nutrient_field = field
            return ModeResult(answer=AMBIGUOUS_PRODUCT, products=[])

        if has_reference or (session.pending_nutrient_field and self._looks_like_clarification(message)):
            return ModeResult(answer=AMBIGUOUS_PRODUCT, products=[])

        if is_nutrition_follow_up and session.discussed_product_id is not None:
            product = self._find_product_by_memory_id(products, session.discussed_product_id)
            if product is None:
                return ModeResult(answer=AMBIGUOUS_PRODUCT, products=[])
            if not field:
                return ModeResult(answer="Which nutrient do you want to know about?", products=[])
            return self._answer_nutrient_for_product(product, field)

        return None

    def _is_new_product_search(self, message: str, session: ConversationSession) -> bool:
        if not session.last_recommended_products:
            return True

        text = self._normalize_text(message)
        if not text:
            return False

        reference = self._resolve_product_reference(message, session.last_recommended_products, session.discussed_product_id)
        has_reference = reference.product is not None or reference.is_ambiguous
        starts_as_nutrition_question = bool(
            re.search(r"\b(how much|what is|what's|tell me|more nutrition|nutritional information)\b", text)
        )
        if has_reference and starts_as_nutrition_question:
            return False
        if self._has_product_reference(message) and not self._has_new_search_signal(text):
            return False

        return self._has_new_search_signal(text)

    @staticmethod
    def _has_new_search_signal(normalized_message: str) -> bool:
        has_phrase = any(phrase in normalized_message for phrase in NEW_SEARCH_PHRASES)
        has_product_term = any(re.search(rf"\b{re.escape(term)}\b", normalized_message) for term in PRODUCT_CATEGORY_TERMS)
        has_written_constraint = bool(extract_written_constraints(normalized_message))
        return (has_phrase and (has_product_term or has_written_constraint)) or has_product_term

    def answer_from_memory_payload(self, message: str, remembered_products: list[dict[str, Any]]) -> ModeResult:
        reference = self._resolve_product_reference(message, remembered_products)
        mentioned_product = reference.product
        if mentioned_product is None:
            return ModeResult(answer=AMBIGUOUS_PRODUCT, products=[])

        field = self._resolve_nutrient_field(message)

        if not field:
            return ModeResult(answer="Which nutrient do you want to know about?", products=[])

        return self._answer_nutrient_for_product(mentioned_product, field)

    @staticmethod
    def _answer_nutrient_for_product(product: dict[str, Any], field: str) -> ModeResult:
        payload = product.get("payload", {}) or {}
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

    @classmethod
    def _resolve_product_reference(
        cls,
        message: str,
        products: list[dict[str, Any]],
        discussed_product_id: str | int | None = None,
    ) -> ProductReference:
        if not products:
            return ProductReference(None)

        ordinal_index = cls._ordinal_index(message)
        if ordinal_index is not None:
            if 0 <= ordinal_index < len(products):
                return ProductReference(products[ordinal_index])
            return ProductReference(None, is_ambiguous=True)

        normalized_message = cls._normalize_text(message)
        products_by_specific_name = sorted(
            products,
            key=lambda item: len(cls._normalize_text(item.get("product_name", ""))),
            reverse=True,
        )
        for product in products_by_specific_name:
            name = cls._normalize_text(product.get("product_name", ""))
            brand = cls._normalize_text(product.get("brand") or "")
            if name and name in normalized_message:
                return ProductReference(product)
            if brand and brand in normalized_message:
                return ProductReference(product)

        if cls._is_current_product_reference(message):
            if discussed_product_id is not None:
                product = cls._find_product_by_memory_id(products, discussed_product_id)
                if product is not None:
                    return ProductReference(product)
            if len(products) == 1:
                return ProductReference(products[0])
            return ProductReference(None, is_ambiguous=True)

        return ProductReference(None)

    @staticmethod
    def _normalize_text(value: Any) -> str:
        text = unicodedata.normalize("NFKD", str(value or ""))
        text = "".join(ch for ch in text if not unicodedata.combining(ch))
        text = re.sub(r"[^a-zA-Z0-9]+", " ", text.lower())
        return re.sub(r"\s+", " ", text).strip()

    @classmethod
    def _ordinal_index(cls, message: str) -> int | None:
        text = cls._normalize_text(message)
        if re.search(r"\b(first|1st|product 1|first product|first one)\b", text):
            return 0
        if re.search(r"\b(second|2nd|product 2|second product|second one)\b", text):
            return 1
        return None

    @classmethod
    def _has_product_reference(cls, message: str) -> bool:
        return cls._ordinal_index(message) is not None or cls._is_current_product_reference(message)

    @classmethod
    def _looks_like_clarification(cls, message: str) -> bool:
        text = cls._normalize_text(message)
        return bool(re.fullmatch(r"(the )?(first|1st|second|2nd)( product| one)?", text))

    @classmethod
    def _is_current_product_reference(cls, message: str) -> bool:
        text = cls._normalize_text(message)
        phrases = {
            "it",
            "this",
            "that",
            "this product",
            "that product",
            "that one",
            "this one",
            "selected product",
            "current product",
        }
        return (
            text in phrases
            or bool(re.search(r"\b(it|this|that)\b", text))
            or any(phrase in text for phrase in ("that product", "that one", "this product", "this one"))
        )

    @staticmethod
    def _product_memory_id(product: dict[str, Any]) -> str | int:
        return product.get("stable_id") or str(product.get("product_name", ""))

    @classmethod
    def _find_product_by_memory_id(cls, products: list[dict[str, Any]], memory_id: str | int) -> dict[str, Any] | None:
        for product in products:
            if cls._product_memory_id(product) == memory_id:
                return product
        return None

    @staticmethod
    def _product_label(product: dict[str, Any]) -> str:
        label = str(product.get("product_name", "Unknown"))
        brand = product.get("brand")
        if brand:
            label += f" ({brand})"
        return label

    @staticmethod
    def _available_nutrition_items(payload: dict[str, Any]) -> list[tuple[str, Any]]:
        items = []
        for field in sorted(set(NUTRIENT_NAME_TO_PAYLOAD_FIELD.values())):
            value = payload.get(field)
            if value not in (None, ""):
                items.append((field, value))
        return items

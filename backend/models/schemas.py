from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProductSummary(BaseModel):
    product_name: str
    brand: str | None = None
    stable_id: str | int | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class ModeResult(BaseModel):
    answer: str
    products: list[ProductSummary] = Field(default_factory=list)
    raw: dict[str, Any] = Field(default_factory=dict)

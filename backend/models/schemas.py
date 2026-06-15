from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProductSummary(BaseModel):
    product_name: str
    brand: str | None = None
    stable_id: str | int | None = Field(default=None, exclude=True)
    payload: dict[str, Any] = Field(default_factory=dict, exclude=True)


class ModeResult(BaseModel):
    answer: str
    products: list[ProductSummary] = Field(default_factory=list)
    raw: dict[str, Any] = Field(default_factory=dict, exclude=True)


class CustomChatRequest(BaseModel):
    session_id: str
    message: str
    constraints: list[str] = Field(default_factory=list)


class CustomChatResponse(BaseModel):
    session_id: str
    answer: str
    products: list[ProductSummary] = Field(default_factory=list)

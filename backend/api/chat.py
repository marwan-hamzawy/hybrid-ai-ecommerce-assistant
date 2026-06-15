from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from backend.models.schemas import CustomChatRequest, CustomChatResponse
from backend.services.conversation_memory import ConversationMemory
from backend.services.custom_agent_service import CustomAgentService


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])

_memory = ConversationMemory()
_custom_service: CustomAgentService | None = None


def get_custom_service() -> CustomAgentService:
    global _custom_service
    if _custom_service is None:
        _custom_service = CustomAgentService(memory=_memory)
    return _custom_service


@router.post("/custom", response_model=CustomChatResponse)
def custom_chat(
    request: CustomChatRequest,
    service: Annotated[CustomAgentService, Depends(get_custom_service)],
) -> CustomChatResponse:
    message = request.message.strip()
    if not request.session_id.strip():
        raise HTTPException(status_code=400, detail="Missing chat session.")
    if not message:
        raise HTTPException(status_code=400, detail="Please enter a message.")
    if len(message.split()) > 15:
        raise HTTPException(status_code=400, detail="Customed mode accepts a maximum of 15 words.")

    try:
        result = service.handle_message(
            session_id=request.session_id,
            message=message,
            selected_constraints=request.constraints,
        )
        return CustomChatResponse(session_id=request.session_id, answer=result.answer, products=result.products)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Customed mode failed")
        raise HTTPException(status_code=503, detail="The assistant is temporarily unavailable. Please try again.") from exc


@router.post("/custom/reset/{session_id}")
def reset_custom_session(session_id: str) -> dict[str, bool]:
    _memory.reset(session_id)
    return {"ok": True}

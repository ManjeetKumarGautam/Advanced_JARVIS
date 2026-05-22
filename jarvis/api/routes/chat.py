"""
JARVIS Chat API Routes.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from jarvis.api.dependencies import get_orchestrator
from jarvis.core.orchestrator import Orchestrator
from jarvis.schemas.chat import ChatMessageRequest, ChatMessageResponse, ConversationCreate

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/message", response_model=dict)
async def send_message(
    request: ChatMessageRequest,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """Send a text message and get an AI response."""
    try:
        response = await orchestrator.process_message(request.content)
        return {
            "status": "success",
            "response": response,
            "conversation_id": orchestrator.conversation.active_conversation_id,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_history(
    conversation_id: int | None = None,
    limit: int = 50,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """Get conversation history."""
    if conversation_id:
        messages = await orchestrator.conversation.get_messages(conversation_id, limit)
        return {"messages": messages}
    else:
        conversations = await orchestrator.conversation.get_conversations()
        return {"conversations": conversations}


@router.post("/conversation")
async def create_conversation(
    request: ConversationCreate,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """Create a new conversation."""
    conv_id = await orchestrator.new_conversation()
    return {"conversation_id": conv_id, "title": request.title}


@router.delete("/conversation/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """Delete a conversation."""
    await orchestrator.conversation.delete_conversation(conversation_id)
    return {"status": "deleted", "conversation_id": conversation_id}

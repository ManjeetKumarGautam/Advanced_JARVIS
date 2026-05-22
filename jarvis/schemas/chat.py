"""
JARVIS Chat Schemas — Request/Response models for chat endpoints.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    """Request to send a chat message."""
    content: str = Field(..., min_length=1, max_length=10000)
    conversation_id: int | None = None
    metadata: dict[str, Any] | None = None


class ChatMessageResponse(BaseModel):
    """Response from AI assistant."""
    id: int
    role: str
    content: str
    conversation_id: int
    tool_calls: list[dict[str, Any]] | None = None
    tokens_used: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationCreate(BaseModel):
    """Create a new conversation."""
    title: str = Field(default="New Conversation", max_length=255)


class ConversationResponse(BaseModel):
    """Conversation summary."""
    id: int
    title: str
    status: str
    message_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationDetail(ConversationResponse):
    """Conversation with messages."""
    messages: list[ChatMessageResponse] = []

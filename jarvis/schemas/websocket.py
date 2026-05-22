"""
JARVIS WebSocket Schemas — Message formats for real-time communication.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class WSEventType(str, Enum):
    """WebSocket event types."""
    # Client → Server
    CHAT_MESSAGE = "chat.message"
    VOICE_START = "voice.start"
    VOICE_STOP = "voice.stop"
    VOICE_AUDIO = "voice.audio"
    SYSTEM_REQUEST = "system.request"
    COMMAND = "command"

    # Server → Client
    CHAT_RESPONSE = "chat.response"
    CHAT_STREAM = "chat.stream"
    CHAT_FUNCTION_CALL = "chat.function_call"
    VOICE_TRANSCRIPT = "voice.transcript"
    VOICE_STATUS = "voice.status"
    SYSTEM_METRICS = "system.metrics"
    AI_STATUS = "ai.status"
    AI_ERROR = "ai.error"
    NOTIFICATION = "notification"


class AIStatus(str, Enum):
    """AI assistant status states."""
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    EXECUTING = "executing"
    ERROR = "error"


class WSMessage(BaseModel):
    """Base WebSocket message."""
    event: WSEventType
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: str | None = None


class WSChatMessage(BaseModel):
    """Chat message via WebSocket."""
    content: str
    conversation_id: int | None = None


class WSStreamChunk(BaseModel):
    """Streaming response chunk."""
    content: str
    is_final: bool = False
    conversation_id: int | None = None


class WSAIStatusUpdate(BaseModel):
    """AI status change notification."""
    status: AIStatus
    message: str = ""
    detail: str | None = None

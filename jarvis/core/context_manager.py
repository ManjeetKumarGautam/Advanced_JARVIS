"""
JARVIS Context Manager — Manages conversation context, user state, and session data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class UserContext:
    """Current user session context."""
    user_id: int = 1
    username: str = "User"
    preferences: dict[str, Any] = field(default_factory=dict)
    session_start: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ConversationContext:
    """Active conversation context."""
    conversation_id: int | None = None
    topic: str = ""
    intent_history: list[str] = field(default_factory=list)
    entities: dict[str, Any] = field(default_factory=dict)
    turn_count: int = 0


class ContextManager:
    """Manages conversation and user context across interactions.

    Tracks the current conversation state, user preferences, and
    extracted entities for context-aware responses.
    """

    def __init__(self) -> None:
        self._user_context = UserContext()
        self._conversation_context = ConversationContext()
        self._global_context: dict[str, Any] = {}

    @property
    def user(self) -> UserContext:
        return self._user_context

    @property
    def conversation(self) -> ConversationContext:
        return self._conversation_context

    def update_user(self, **kwargs: Any) -> None:
        """Update user context fields."""
        for key, value in kwargs.items():
            if hasattr(self._user_context, key):
                setattr(self._user_context, key, value)

    def update_conversation(self, **kwargs: Any) -> None:
        """Update conversation context fields."""
        for key, value in kwargs.items():
            if hasattr(self._conversation_context, key):
                setattr(self._conversation_context, key, value)

    def add_intent(self, intent: str) -> None:
        """Record an intent for context tracking."""
        self._conversation_context.intent_history.append(intent)
        # Keep last 20 intents
        if len(self._conversation_context.intent_history) > 20:
            self._conversation_context.intent_history = (
                self._conversation_context.intent_history[-20:]
            )

    def add_entity(self, key: str, value: Any) -> None:
        """Store an extracted entity."""
        self._conversation_context.entities[key] = value

    def increment_turn(self) -> None:
        """Increment the conversation turn counter."""
        self._conversation_context.turn_count += 1

    def set_global(self, key: str, value: Any) -> None:
        """Set a global context value."""
        self._global_context[key] = value

    def get_global(self, key: str, default: Any = None) -> Any:
        """Get a global context value."""
        return self._global_context.get(key, default)

    def new_conversation(self, conversation_id: int | None = None) -> None:
        """Reset conversation context for a new conversation."""
        self._conversation_context = ConversationContext(
            conversation_id=conversation_id
        )

    def get_context_summary(self) -> dict[str, Any]:
        """Get a summary of current context for AI prompting."""
        return {
            "user_id": self._user_context.user_id,
            "username": self._user_context.username,
            "conversation_id": self._conversation_context.conversation_id,
            "turn_count": self._conversation_context.turn_count,
            "recent_intents": self._conversation_context.intent_history[-5:],
            "entities": self._conversation_context.entities,
            "topic": self._conversation_context.topic,
        }

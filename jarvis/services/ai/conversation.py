"""
JARVIS Conversation Service — Manages conversation state and message persistence.
"""

from __future__ import annotations

from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from jarvis.models.conversation import Conversation, Message
from jarvis.models.database import get_session


class ConversationService:
    """Manages conversation lifecycle and message storage."""

    def __init__(self) -> None:
        self._active_conversation_id: int | None = None
        self._in_memory_history: list[dict[str, str]] = []

    @property
    def active_conversation_id(self) -> int | None:
        return self._active_conversation_id

    def get_history(self, max_messages: int = 20) -> list[dict[str, str]]:
        """Get recent in-memory conversation history for Gemini context."""
        return self._in_memory_history[-max_messages:]

    def add_to_history(self, role: str, content: str) -> None:
        """Add a message to the in-memory history."""
        self._in_memory_history.append({"role": role, "content": content})

    def clear_history(self) -> None:
        """Clear in-memory conversation history."""
        self._in_memory_history.clear()

    async def create_conversation(
        self, user_id: int = 1, title: str = "New Conversation"
    ) -> int:
        """Create a new conversation and set it as active.

        Returns:
            The new conversation ID.
        """
        async with get_session() as session:
            conversation = Conversation(
                user_id=user_id,
                title=title,
                status="active",
            )
            session.add(conversation)
            await session.flush()
            self._active_conversation_id = conversation.id
            self._in_memory_history.clear()
            logger.info("Created conversation: {} (ID: {})", title, conversation.id)
            return conversation.id

    async def save_message(
        self,
        role: str,
        content: str,
        conversation_id: int | None = None,
        tool_calls: dict | None = None,
        tool_results: dict | None = None,
        tokens_used: float | None = None,
    ) -> int:
        """Save a message to the database.

        Returns:
            The message ID.
        """
        conv_id = conversation_id or self._active_conversation_id

        if not conv_id:
            conv_id = await self.create_conversation()

        async with get_session() as session:
            message = Message(
                conversation_id=conv_id,
                role=role,
                content=content,
                tool_calls=tool_calls,
                tool_results=tool_results,
                tokens_used=tokens_used,
            )
            session.add(message)
            await session.flush()

            # Keep in-memory history in sync
            self.add_to_history(role, content)

            return message.id

    async def get_conversations(self, user_id: int = 1, limit: int = 20) -> list[dict]:
        """Get recent conversations for a user."""
        async with get_session() as session:
            stmt = (
                select(Conversation)
                .where(Conversation.user_id == user_id)
                .order_by(Conversation.updated_at.desc())
                .limit(limit)
            )
            result = await session.execute(stmt)
            conversations = result.scalars().all()

            return [
                {
                    "id": c.id,
                    "title": c.title,
                    "status": c.status,
                    "created_at": c.created_at.isoformat() if c.created_at else None,
                    "updated_at": c.updated_at.isoformat() if c.updated_at else None,
                }
                for c in conversations
            ]

    async def get_messages(
        self, conversation_id: int, limit: int = 50
    ) -> list[dict]:
        """Get messages from a conversation."""
        async with get_session() as session:
            stmt = (
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.created_at.asc())
                .limit(limit)
            )
            result = await session.execute(stmt)
            messages = result.scalars().all()

            return [
                {
                    "id": m.id,
                    "role": m.role,
                    "content": m.content,
                    "tool_calls": m.tool_calls,
                    "created_at": m.created_at.isoformat() if m.created_at else None,
                }
                for m in messages
            ]

    async def load_conversation(self, conversation_id: int) -> None:
        """Load a conversation into active memory."""
        messages = await self.get_messages(conversation_id)
        self._active_conversation_id = conversation_id
        self._in_memory_history = [
            {"role": m["role"], "content": m["content"]}
            for m in messages
            if m["role"] in ("user", "assistant")
        ]
        logger.info("Loaded conversation {} with {} messages", conversation_id, len(messages))

    async def delete_conversation(self, conversation_id: int) -> None:
        """Delete a conversation and its messages."""
        async with get_session() as session:
            stmt = select(Conversation).where(Conversation.id == conversation_id)
            result = await session.execute(stmt)
            conversation = result.scalar_one_or_none()
            if conversation:
                await session.delete(conversation)
                logger.info("Deleted conversation: {}", conversation_id)

                if self._active_conversation_id == conversation_id:
                    self._active_conversation_id = None
                    self._in_memory_history.clear()

    async def auto_title(self, conversation_id: int, first_message: str) -> None:
        """Auto-generate a title from the first message."""
        title = first_message[:80].strip()
        if len(first_message) > 80:
            title += "..."

        async with get_session() as session:
            stmt = select(Conversation).where(Conversation.id == conversation_id)
            result = await session.execute(stmt)
            conversation = result.scalar_one_or_none()
            if conversation:
                conversation.title = title

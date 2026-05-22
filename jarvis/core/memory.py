"""
JARVIS AI Memory — Long-term and short-term memory system.

Stores user preferences, learned facts, and contextual knowledge
that persists across sessions.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from loguru import logger
from sqlalchemy import select

from jarvis.models.database import get_session
from jarvis.models.memory import Memory


class AIMemory:
    """AI memory system for learning and remembering user preferences.

    Provides short-term (session) and long-term (database) memory
    for context-aware, personalized responses.
    """

    def __init__(self) -> None:
        # Short-term session memory
        self._short_term: dict[str, Any] = {}
        # Cache of frequently accessed long-term memories
        self._cache: dict[str, str] = {}

    def remember_short(self, key: str, value: Any) -> None:
        """Store something in short-term memory (session only)."""
        self._short_term[key] = value

    def recall_short(self, key: str, default: Any = None) -> Any:
        """Recall from short-term memory."""
        return self._short_term.get(key, default)

    async def remember(
        self,
        content: str,
        memory_type: str = "fact",
        user_id: int = 1,
        importance: float = 0.5,
    ) -> None:
        """Store something in long-term memory (database).

        Args:
            content: The information to remember.
            memory_type: Type of memory (fact, preference, habit, context).
            user_id: User ID the memory belongs to.
            importance: Importance score (0.0-1.0).
        """
        async with get_session() as session:
            memory = Memory(
                user_id=user_id,
                memory_type=memory_type,
                content=content,
                importance=importance,
            )
            session.add(memory)
            logger.debug("Stored memory: [{}] {}", memory_type, content[:50])

    async def recall(
        self,
        query: str | None = None,
        memory_type: str | None = None,
        user_id: int = 1,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Recall memories from long-term storage.

        Args:
            query: Search query (basic text search for now, will use embeddings later).
            memory_type: Filter by memory type.
            user_id: User ID.
            limit: Max results.

        Returns:
            List of matching memory dicts.
        """
        async with get_session() as session:
            stmt = select(Memory).where(Memory.user_id == user_id)

            if memory_type:
                stmt = stmt.where(Memory.memory_type == memory_type)

            stmt = stmt.order_by(Memory.importance.desc(), Memory.created_at.desc())
            stmt = stmt.limit(limit)

            result = await session.execute(stmt)
            memories = result.scalars().all()

            # Update access count
            for mem in memories:
                mem.access_count += 1
                mem.last_accessed = datetime.now(timezone.utc)

            return [
                {
                    "id": m.id,
                    "type": m.memory_type,
                    "content": m.content,
                    "importance": m.importance,
                    "access_count": m.access_count,
                }
                for m in memories
            ]

    async def get_user_preferences(self, user_id: int = 1) -> dict[str, str]:
        """Get all stored user preferences."""
        memories = await self.recall(memory_type="preference", user_id=user_id, limit=50)
        return {m["content"].split(":")[0].strip(): m["content"].split(":", 1)[1].strip()
                for m in memories if ":" in m["content"]}

    async def forget(self, memory_id: int) -> None:
        """Delete a specific memory."""
        async with get_session() as session:
            stmt = select(Memory).where(Memory.id == memory_id)
            result = await session.execute(stmt)
            memory = result.scalar_one_or_none()
            if memory:
                await session.delete(memory)
                logger.debug("Forgot memory: {}", memory_id)

    def clear_short_term(self) -> None:
        """Clear all short-term memories."""
        self._short_term.clear()

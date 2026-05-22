"""
JARVIS User Model.
"""

from __future__ import annotations

from sqlalchemy import JSON, Boolean, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from jarvis.models.base import BaseModel


class User(BaseModel):
    """User account model."""

    __tablename__ = "users"

    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    face_encoding: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    voice_print: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    preferences: Mapped[dict | None] = mapped_column(JSON, default=dict)

    # Relationships
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    memories = relationship("Memory", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}')>"

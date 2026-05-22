"""
JARVIS Voice Schemas.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class TranscriptionRequest(BaseModel):
    """Request to transcribe audio."""
    language: str = Field(default="en")


class TranscriptionResponse(BaseModel):
    """Transcription result."""
    text: str
    language: str
    confidence: float
    duration: float


class SynthesisRequest(BaseModel):
    """Request to synthesize speech from text."""
    text: str = Field(..., min_length=1, max_length=5000)
    voice: str | None = None
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


class VoiceStatus(BaseModel):
    """Voice pipeline status."""
    is_listening: bool = False
    is_recording: bool = False
    is_speaking: bool = False
    wake_word_active: bool = False
    current_transcript: str = ""

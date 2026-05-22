"""
JARVIS Speech-to-Text — Whisper-based speech recognition.

Uses faster-whisper for efficient local speech transcription.
"""

from __future__ import annotations

import asyncio
import io
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from loguru import logger

from config.settings import get_settings
from jarvis.utils.helpers import run_in_thread


class SpeechToText:
    """Whisper-based speech-to-text engine using faster-whisper.

    Provides local, private speech recognition with multiple model sizes.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        self._model: Any = None
        self._model_size: str = self._settings.whisper_model
        self._language: str = self._settings.whisper_language

    def _load_model(self) -> None:
        """Lazy-load the Whisper model."""
        if self._model is not None:
            return

        try:
            from faster_whisper import WhisperModel

            device = "cuda" if self._settings.enable_gpu else "cpu"
            compute_type = "float16" if device == "cuda" else "int8"

            logger.info(
                "Loading Whisper model: {} (device={}, compute={})",
                self._model_size,
                device,
                compute_type,
            )

            self._model = WhisperModel(
                self._model_size,
                device=device,
                compute_type=compute_type,
            )

            logger.info("Whisper model loaded successfully")

        except ImportError:
            logger.warning("faster-whisper not installed. STT will be unavailable.")
            raise
        except Exception as e:
            logger.error("Failed to load Whisper model: {}", str(e))
            raise

    async def transcribe(
        self,
        audio_data: bytes | np.ndarray | str | Path,
        language: str | None = None,
    ) -> dict:
        """Transcribe audio to text.

        Args:
            audio_data: Raw PCM bytes, numpy array, or path to audio file.
            language: Language code (e.g., "en"). None for auto-detect.

        Returns:
            Dict with keys: text, language, confidence, duration
        """
        return await run_in_thread(self._transcribe_sync, audio_data, language)

    def _transcribe_sync(
        self,
        audio_data: bytes | np.ndarray | str | Path,
        language: str | None = None,
    ) -> dict:
        """Synchronous transcription (runs in thread pool)."""
        self._load_model()

        lang = language or self._language

        try:
            # Handle different input types
            if isinstance(audio_data, (str, Path)):
                audio_input = str(audio_data)
            elif isinstance(audio_data, bytes):
                # Save to temp file for faster-whisper
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    from jarvis.services.voice.audio_utils import save_wav
                    save_wav(audio_data, tmp.name)
                    audio_input = tmp.name
            elif isinstance(audio_data, np.ndarray):
                audio_input = audio_data
            else:
                raise ValueError(f"Unsupported audio type: {type(audio_data)}")

            segments, info = self._model.transcribe(
                audio_input,
                language=lang if lang != "auto" else None,
                beam_size=5,
                word_timestamps=False,
                vad_filter=True,
            )

            # Collect all segments
            text_parts = []
            total_confidence = 0.0
            segment_count = 0

            for segment in segments:
                text_parts.append(segment.text.strip())
                total_confidence += segment.avg_log_prob
                segment_count += 1

            full_text = " ".join(text_parts).strip()
            avg_confidence = (
                total_confidence / segment_count if segment_count > 0 else 0.0
            )

            result = {
                "text": full_text,
                "language": info.language or lang,
                "confidence": min(1.0, max(0.0, 1.0 + avg_confidence)),  # Normalize
                "duration": info.duration,
            }

            if full_text:
                logger.info(
                    "Transcribed ({:.1f}s): '{}'",
                    info.duration,
                    full_text[:100],
                )

            return result

        except Exception as e:
            logger.error("Transcription error: {}", str(e))
            return {
                "text": "",
                "language": lang,
                "confidence": 0.0,
                "duration": 0.0,
                "error": str(e),
            }

    @property
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self._model is not None

"""
JARVIS Wake Word Detection — "Hey Jarvis" activation.

Uses Picovoice Porcupine for efficient, always-on keyword spotting.
Falls back to a simple energy-based detection if Porcupine is unavailable.
"""

from __future__ import annotations

import asyncio
import struct
from typing import Any, Callable, Coroutine

from loguru import logger

from config.constants import AUDIO_SAMPLE_RATE, WAKE_WORD
from config.settings import get_settings
from jarvis.services.voice.audio_utils import calculate_rms


class WakeWordDetector:
    """Detects the wake word "Hey Jarvis" using Porcupine.

    Falls back to basic energy detection if Porcupine access key is not provided.
    """

    def __init__(self, callback: Callable[[], Coroutine] | None = None) -> None:
        """
        Args:
            callback: Async function to call when wake word is detected.
        """
        self._settings = get_settings()
        self._callback = callback
        self._porcupine: Any = None
        self._is_running = False
        self._use_porcupine = bool(self._settings.porcupine_access_key)

    async def start(self) -> None:
        """Initialize and start the wake word detector."""
        if self._use_porcupine:
            await self._init_porcupine()
        else:
            logger.warning(
                "Porcupine access key not set. Wake word detection will use basic mode. "
                "Get a free key at https://console.picovoice.ai/"
            )
        self._is_running = True
        logger.info("Wake word detector started (engine={})", 
                     "porcupine" if self._use_porcupine else "basic")

    async def _init_porcupine(self) -> None:
        """Initialize Porcupine wake word engine."""
        try:
            import pvporcupine

            self._porcupine = pvporcupine.create(
                access_key=self._settings.porcupine_access_key,
                keywords=[WAKE_WORD],
                sensitivities=[0.7],
            )
            logger.info("Porcupine initialized | keyword='{}' | frame_length={}",
                        WAKE_WORD, self._porcupine.frame_length)

        except ImportError:
            logger.warning("pvporcupine not installed. Using basic wake word detection.")
            self._use_porcupine = False
        except Exception as e:
            logger.error("Porcupine initialization failed: {}. Using basic mode.", str(e))
            self._use_porcupine = False

    async def process_audio(self, audio_chunk: bytes) -> bool:
        """Process an audio chunk for wake word detection.

        Args:
            audio_chunk: Raw PCM audio (16-bit, 16kHz, mono).

        Returns:
            True if wake word was detected.
        """
        if not self._is_running:
            return False

        if self._use_porcupine and self._porcupine:
            return await self._process_porcupine(audio_chunk)
        else:
            return self._process_basic(audio_chunk)

    async def _process_porcupine(self, audio_chunk: bytes) -> bool:
        """Process audio with Porcupine engine."""
        try:
            frame_length = self._porcupine.frame_length
            required_bytes = frame_length * 2  # 16-bit audio

            if len(audio_chunk) < required_bytes:
                return False

            # Convert bytes to int16 array
            pcm = struct.unpack_from(f"{frame_length}h", audio_chunk)

            keyword_index = self._porcupine.process(pcm)

            if keyword_index >= 0:
                logger.info("🎤 Wake word '{}' detected!", WAKE_WORD)
                if self._callback:
                    await self._callback()
                return True

            return False

        except Exception as e:
            logger.error("Porcupine processing error: {}", str(e))
            return False

    def _process_basic(self, audio_chunk: bytes) -> bool:
        """Basic wake word detection using energy levels (fallback).

        This is a simplified placeholder — it detects when audio energy
        exceeds a threshold, which isn't true wake word detection.
        Real wake word detection requires Porcupine or a similar engine.
        """
        energy = calculate_rms(audio_chunk)
        # Basic mode just detects voice activity, not actual wake words
        return False  # Disabled in basic mode — user must use push-to-talk

    async def stop(self) -> None:
        """Stop the wake word detector and free resources."""
        self._is_running = False
        if self._porcupine:
            self._porcupine.delete()
            self._porcupine = None
        logger.info("Wake word detector stopped")

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def frame_length(self) -> int:
        """Get the required frame length for audio processing."""
        if self._porcupine:
            return self._porcupine.frame_length
        return 512

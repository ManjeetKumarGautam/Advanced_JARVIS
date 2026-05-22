"""
JARVIS Voice Activity Detection — Detects when the user is speaking.

Uses a combination of RMS energy threshold and optional WebRTC VAD
to determine speech boundaries (start/stop of speaking).
"""

from __future__ import annotations

import collections
from loguru import logger

from jarvis.services.voice.audio_utils import calculate_rms
from config.constants import SILENCE_THRESHOLD, SILENCE_DURATION, AUDIO_SAMPLE_RATE, AUDIO_CHUNK_SIZE


class VoiceActivityDetector:
    """Detects voice activity in audio streams.

    Uses RMS energy levels with a sliding window to determine
    when the user starts and stops speaking.
    """

    def __init__(
        self,
        energy_threshold: float = SILENCE_THRESHOLD,
        silence_duration: float = SILENCE_DURATION,
        sample_rate: int = AUDIO_SAMPLE_RATE,
        chunk_size: int = AUDIO_CHUNK_SIZE,
    ) -> None:
        self._energy_threshold = energy_threshold
        self._silence_duration = silence_duration
        self._sample_rate = sample_rate
        self._chunk_size = chunk_size

        # Calculate how many silent chunks = silence duration
        chunk_duration = chunk_size / sample_rate
        self._max_silent_chunks = int(silence_duration / chunk_duration)

        self._silent_chunks = 0
        self._is_speaking = False
        self._energy_history: collections.deque[float] = collections.deque(maxlen=50)

        # Try to use WebRTC VAD for more accurate detection
        self._webrtc_vad = None
        try:
            import webrtcvad
            self._webrtc_vad = webrtcvad.Vad(2)  # Aggressiveness mode 2
            logger.debug("WebRTC VAD initialized")
        except ImportError:
            logger.debug("WebRTC VAD not available, using RMS-only detection")

    def process_chunk(self, audio_chunk: bytes) -> dict:
        """Process an audio chunk and return VAD status.

        Args:
            audio_chunk: Raw PCM audio bytes (16-bit, mono).

        Returns:
            Dict with keys: is_speech, energy, started, stopped
        """
        energy = calculate_rms(audio_chunk)
        self._energy_history.append(energy)

        # Use WebRTC VAD if available, fallback to RMS
        is_speech = False
        if self._webrtc_vad:
            try:
                # WebRTC VAD needs specific frame sizes (10, 20, or 30ms)
                frame_length = int(self._sample_rate * 0.02) * 2  # 20ms frame, 16-bit
                if len(audio_chunk) >= frame_length:
                    is_speech = self._webrtc_vad.is_speech(
                        audio_chunk[:frame_length], self._sample_rate
                    )
            except Exception:
                is_speech = energy > self._energy_threshold
        else:
            is_speech = energy > self._energy_threshold

        # Track state transitions
        started = False
        stopped = False

        if is_speech:
            self._silent_chunks = 0
            if not self._is_speaking:
                self._is_speaking = True
                started = True
                logger.debug("Speech started (energy={:.4f})", energy)
        else:
            if self._is_speaking:
                self._silent_chunks += 1
                if self._silent_chunks >= self._max_silent_chunks:
                    self._is_speaking = False
                    stopped = True
                    self._silent_chunks = 0
                    logger.debug("Speech ended after {:.1f}s silence", self._silence_duration)

        return {
            "is_speech": is_speech,
            "is_speaking": self._is_speaking,
            "energy": energy,
            "started": started,
            "stopped": stopped,
        }

    def reset(self) -> None:
        """Reset the VAD state."""
        self._silent_chunks = 0
        self._is_speaking = False
        self._energy_history.clear()

    @property
    def average_energy(self) -> float:
        """Get the average energy level from recent history."""
        if not self._energy_history:
            return 0.0
        return sum(self._energy_history) / len(self._energy_history)

    @property
    def is_speaking(self) -> bool:
        return self._is_speaking

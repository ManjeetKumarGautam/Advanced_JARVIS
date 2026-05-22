"""
JARVIS Audio Utilities — Common audio processing functions.
"""

from __future__ import annotations

import io
import struct
import wave
from pathlib import Path

import numpy as np
from loguru import logger

from config.constants import AUDIO_CHANNELS, AUDIO_SAMPLE_RATE


def audio_bytes_to_numpy(audio_bytes: bytes, sample_width: int = 2) -> np.ndarray:
    """Convert raw audio bytes to numpy array.

    Args:
        audio_bytes: Raw PCM audio data.
        sample_width: Bytes per sample (2 = 16-bit).

    Returns:
        Numpy float32 array normalized to [-1, 1].
    """
    if sample_width == 2:
        dtype = np.int16
    elif sample_width == 4:
        dtype = np.int32
    else:
        dtype = np.int16

    audio_array = np.frombuffer(audio_bytes, dtype=dtype)
    return audio_array.astype(np.float32) / np.iinfo(dtype).max


def numpy_to_audio_bytes(audio_array: np.ndarray, sample_width: int = 2) -> bytes:
    """Convert numpy array to raw audio bytes."""
    if sample_width == 2:
        dtype = np.int16
        max_val = np.iinfo(np.int16).max
    else:
        dtype = np.int32
        max_val = np.iinfo(np.int32).max

    scaled = (audio_array * max_val).astype(dtype)
    return scaled.tobytes()


def save_wav(audio_data: bytes | np.ndarray, filepath: str | Path,
             sample_rate: int = AUDIO_SAMPLE_RATE, channels: int = AUDIO_CHANNELS) -> Path:
    """Save audio data to a WAV file.

    Args:
        audio_data: Raw bytes or numpy array.
        filepath: Output file path.
        sample_rate: Audio sample rate.
        channels: Number of audio channels.

    Returns:
        Path to the saved file.
    """
    filepath = Path(filepath)

    if isinstance(audio_data, np.ndarray):
        audio_data = numpy_to_audio_bytes(audio_data)

    with wave.open(str(filepath), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(audio_data)

    logger.debug("Saved WAV file: {} ({:.1f}s)", filepath, len(audio_data) / (sample_rate * 2))
    return filepath


def get_audio_duration(audio_bytes: bytes, sample_rate: int = AUDIO_SAMPLE_RATE) -> float:
    """Calculate audio duration in seconds."""
    return len(audio_bytes) / (sample_rate * 2)  # 16-bit mono


def calculate_rms(audio_chunk: bytes) -> float:
    """Calculate the RMS (Root Mean Square) energy of an audio chunk.

    Used for voice activity detection and audio visualization.
    """
    if not audio_chunk:
        return 0.0

    count = len(audio_chunk) // 2
    if count == 0:
        return 0.0

    shorts = struct.unpack(f"{count}h", audio_chunk)
    sum_squares = sum(s * s for s in shorts)
    rms = (sum_squares / count) ** 0.5
    return rms / 32768.0  # Normalize to [0, 1]


def audio_to_wav_buffer(audio_bytes: bytes, sample_rate: int = AUDIO_SAMPLE_RATE) -> io.BytesIO:
    """Convert raw audio bytes to an in-memory WAV buffer."""
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(AUDIO_CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_bytes)
    buffer.seek(0)
    return buffer

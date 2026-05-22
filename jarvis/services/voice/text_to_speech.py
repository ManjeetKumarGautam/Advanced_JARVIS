"""
JARVIS Text-to-Speech — Voice synthesis engine.

Supports multiple backends:
- edge-tts: Free, high-quality, requires internet (default)
- ElevenLabs: Premium quality, requires API key
"""

from __future__ import annotations

import asyncio
import io
import tempfile
from pathlib import Path
from typing import Any

from loguru import logger

from config.settings import get_settings


class TextToSpeech:
    """Text-to-speech engine with multiple backend support.

    Default backend is edge-tts (Microsoft Edge TTS), which provides
    high-quality voices for free. ElevenLabs is available as a premium option.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        self._engine = self._settings.tts_engine
        self._voice = self._settings.tts_voice
        self._temp_dir = Path(tempfile.mkdtemp(prefix="jarvis_tts_"))

    async def synthesize(
        self,
        text: str,
        voice: str | None = None,
        output_path: str | Path | None = None,
    ) -> Path:
        """Synthesize speech from text.

        Args:
            text: Text to speak.
            voice: Voice name/ID override.
            output_path: Output file path. Auto-generated if None.

        Returns:
            Path to the generated audio file.
        """
        if not text.strip():
            raise ValueError("Cannot synthesize empty text")

        voice = voice or self._voice

        if output_path:
            out_path = Path(output_path)
        else:
            out_path = self._temp_dir / f"tts_{hash(text) & 0xFFFFFFFF:08x}.mp3"

        if self._engine == "elevenlabs":
            return await self._synthesize_elevenlabs(text, voice, out_path)
        else:
            return await self._synthesize_edge_tts(text, voice, out_path)

    async def _synthesize_edge_tts(self, text: str, voice: str, output_path: Path) -> Path:
        """Synthesize using Microsoft Edge TTS (free)."""
        try:
            import edge_tts

            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(output_path))

            logger.debug(
                "TTS synthesized ({} chars) -> {}",
                len(text),
                output_path.name,
            )
            return output_path

        except ImportError:
            logger.error("edge-tts not installed. Run: pip install edge-tts")
            raise
        except Exception as e:
            logger.error("Edge TTS error: {}", str(e))
            raise

    async def _synthesize_elevenlabs(self, text: str, voice_id: str, output_path: Path) -> Path:
        """Synthesize using ElevenLabs API (premium)."""
        try:
            import httpx

            api_key = self._settings.elevenlabs_api_key
            if not api_key:
                raise ValueError("ELEVENLABS_API_KEY not set")

            el_voice_id = self._settings.elevenlabs_voice_id or voice_id

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice_id}",
                    headers={
                        "xi-api-key": api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "text": text,
                        "model_id": "eleven_monolingual_v1",
                        "voice_settings": {
                            "stability": 0.6,
                            "similarity_boost": 0.85,
                        },
                    },
                    timeout=30.0,
                )
                response.raise_for_status()

                output_path.write_bytes(response.content)
                logger.debug("ElevenLabs TTS synthesized -> {}", output_path.name)
                return output_path

        except Exception as e:
            logger.error("ElevenLabs TTS error: {}", str(e))
            # Fallback to edge-tts
            logger.info("Falling back to edge-tts")
            return await self._synthesize_edge_tts(text, self._voice, output_path)

    async def get_available_voices(self) -> list[dict[str, str]]:
        """List available TTS voices."""
        try:
            import edge_tts
            voices = await edge_tts.list_voices()
            return [
                {"name": v["ShortName"], "gender": v["Gender"], "locale": v["Locale"]}
                for v in voices
                if v["Locale"].startswith("en-")
            ]
        except Exception:
            return [{"name": self._voice, "gender": "Male", "locale": "en-US"}]

    def cleanup(self) -> None:
        """Clean up temporary audio files."""
        import shutil
        try:
            shutil.rmtree(self._temp_dir, ignore_errors=True)
        except Exception:
            pass

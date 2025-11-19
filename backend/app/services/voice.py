"""Utilities for voice-to-text and text-to-speech interactions."""

from __future__ import annotations

import base64
import logging
from typing import Tuple

from ..config import settings
from .rag import get_openai_client

logger = logging.getLogger(__name__)


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.wav") -> str:
    """Convert uploaded audio into text using the configured OpenAI model."""
    client = get_openai_client()
    try:
        result = client.audio.transcriptions.create(
            model=settings.openai_transcribe_model,
            file=(filename, audio_bytes),
        )
    except Exception as exc:  # pragma: no cover - depends on OpenAI API
        logger.error("Erro na transcricao de audio: %s", exc)
        raise RuntimeError("Falha ao transcrever o audio.") from exc

    text = getattr(result, "text", None)
    if not text:
        raise RuntimeError("Transcricao vazia retornada pela OpenAI.")
    return text.strip()


def synthesize_speech(text: str) -> Tuple[bytes, str]:
    """Generate spoken audio (mp3) from text."""
    client = get_openai_client()
    try:
        response = client.audio.speech.create(
            model=settings.openai_tts_model,
            voice=settings.openai_tts_voice,
            input=text,
            response_format="mp3",
        )
    except Exception as exc:  # pragma: no cover - depends on OpenAI API
        logger.error("Erro na sintese de voz: %s", exc)
        raise RuntimeError("Falha ao gerar audio da resposta.") from exc

    audio_bytes: bytes | None = None
    content_type = "audio/mpeg"

    if hasattr(response, "read"):
        audio_bytes = response.read()
        response_headers = getattr(getattr(response, "response", None), "headers", {})
        if response_headers:
            content_type = response_headers.get("content-type", content_type)
    elif hasattr(response, "audio"):
        audio_bytes = response.audio
    elif hasattr(response, "data"):
        audio_bytes = response.data

    if not audio_bytes:
        raise RuntimeError("Resposta do TTS nao trouxe dados de audio.")

    return audio_bytes, content_type


def encode_audio_base64(data: bytes) -> str:
    """Encode binary audio into a base64 string for transport."""
    return base64.b64encode(data).decode("ascii")

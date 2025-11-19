"""Integrations for outbound WhatsApp messaging."""

from __future__ import annotations

import asyncio
import logging

import httpx

from ..config import settings

logger = logging.getLogger(__name__)

TRIGGER_MESSAGES = {
    "alert_medical": (
        "Ola! Recebemos uma resposta que indica necessidade de atencao medica. "
        "Nossa equipe entrara em contato em breve para oferecer suporte."
    ),
    "encouragement": (
        "Parabens por dar mais um passo na sua jornada! Continue respondendo ao app."
    ),
}


def build_trigger_message(trigger_tag: str | None, answer_text: str) -> str:
    """Return a WhatsApp message for the given trigger."""
    if not trigger_tag:
        return f"Nova resposta do usuario: {answer_text}"
    base = TRIGGER_MESSAGES.get(trigger_tag)
    if base:
        return base
    return f"[{trigger_tag}] Nova resposta do usuario: {answer_text}"


async def send_whatsapp_message(recipient_phone: str, body: str) -> bool:
    """Send a WhatsApp Cloud API message. Returns True if successful."""
    if not (settings.whatsapp_api_url and settings.whatsapp_api_token and settings.whatsapp_phone_number_id):
        logger.info("WhatsApp messaging skipped: configuration is incomplete.")
        return False

    endpoint = f"{settings.whatsapp_api_url.rstrip('/')}/{settings.whatsapp_phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_api_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": recipient_phone,
        "type": "text",
        "text": {"body": body},
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(10, connect=5)) as client:
        try:
            response = await client.post(endpoint, json=payload, headers=headers)
            response.raise_for_status()
            logger.info("WhatsApp message sent to %s", recipient_phone)
            return True
        except httpx.HTTPError as exc:  # pragma: no cover - integration path
            logger.error("Failed to send WhatsApp message: %s", exc)
            return False


def fire_and_forget(coro) -> None:
    """Schedule async messaging without blocking the request cycle."""
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(coro)
    except RuntimeError:
        asyncio.run(coro)

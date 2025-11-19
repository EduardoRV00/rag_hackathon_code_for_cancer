"""Ferramentas para envio de mensagens via WhatsApp Cloud API.

Este módulo fornece uma estrutura inicial para integração futura.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Any

import httpx

from app.config import settings


@dataclass
class WhatsAppConfig:
    api_url: str | None
    phone_number_id: str | None
    api_token: str | None


def load_config() -> WhatsAppConfig:
    return WhatsAppConfig(
        api_url=settings.whatsapp_api_url,
        phone_number_id=settings.whatsapp_phone_number_id,
        api_token=settings.whatsapp_api_token,
    )


def build_message_payload(recipient_phone: str, text: str) -> dict[str, Any]:
    """Retorna o payload padrão para envio de texto."""
    return {
        "messaging_product": "whatsapp",
        "to": recipient_phone,
        "type": "text",
        "text": {"preview_url": False, "body": text},
    }


def send_whatsapp_message(recipient_phone: str, text: str, timeout: float = 10.0) -> dict[str, Any]:
    """Envia uma mensagem simples via WhatsApp Cloud API."""
    config = load_config()
    if not (config.api_url and config.phone_number_id and config.api_token):
        raise RuntimeError("Configuração do WhatsApp incompleta. Verifique as variáveis no arquivo .env.")

    endpoint = f"{config.api_url.rstrip('/')}/{config.phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {config.api_token}",
        "Content-Type": "application/json",
    }
    payload = build_message_payload(recipient_phone, text)

    with httpx.Client(timeout=timeout) as client:
        response = client.post(endpoint, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="Envia mensagens via WhatsApp Cloud API.")
    parser.add_argument("phone", help="Número do destinatário em formato E.164 (ex.: 5599999999999).")
    parser.add_argument("message", help="Mensagem em texto puro.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Exibe o payload gerado sem enviar a mensagem.",
    )
    args = parser.parse_args()

    payload = build_message_payload(args.phone, args.message)
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=True, indent=2))
        return

    try:
        result = send_whatsapp_message(args.phone, args.message)
        print(json.dumps(result, ensure_ascii=True, indent=2))
    except Exception as exc:  # pragma: no cover - CLI aid
        raise SystemExit(f"Falha ao enviar mensagem: {exc}") from exc


if __name__ == "__main__":
    main()

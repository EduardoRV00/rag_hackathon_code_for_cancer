"""Ferramentas para sanitizar dados do banco local."""

from __future__ import annotations

import argparse
from typing import Any, Iterable

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import RagDocument, User


def mask_email(email: str) -> str:
    prefix, _, domain = email.partition("@")
    if not domain:
        return email
    masked = prefix[:2] + "***"
    return f"{masked}@{domain}"


def mask_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    return f"{phone[:3]}***{phone[-2:]}" if len(phone) > 5 else "***"


def sanitize_users(session: Session) -> int:
    users: Iterable[User] = session.execute(select(User)).scalars()
    count = 0
    for user in users:
        if user.email:
            user.email = mask_email(user.email)
        if user.phone_number:
            user.phone_number = mask_phone(user.phone_number)
        user.full_name = None
        user.password_hash = "***"
        count += 1
    return count


def sanitize_rag_documents(session: Session) -> int:
    documents: Iterable[RagDocument] = session.execute(select(RagDocument)).scalars()
    count = 0
    for document in documents:
        document.content = "[REDACTED]"
        count += 1
    return count


def mark_all_users_anonymous(session: Session) -> int:
    """Define flags genéricas para todos os usuários."""
    result = session.execute(
        update(User).values(full_name=None, phone_number=None),
    )
    return result.rowcount


def main(delete_documents: bool = False) -> None:
    with SessionLocal() as session:
        total_users = sanitize_users(session)
        total_documents = 0
        if delete_documents:
            total_documents = sanitize_rag_documents(session)
        session.commit()
    print(f"Usuarios sanitizados: {total_users}")
    if delete_documents:
        print(f"Documentos sanitizados: {total_documents}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sanitiza dados sensiveis do banco local.")
    parser.add_argument(
        "--remove-documents",
        action="store_true",
        help="Redefine o conteudo dos documentos RAG para [REDACTED].",
    )
    args = parser.parse_args()
    main(delete_documents=args.remove_documents)

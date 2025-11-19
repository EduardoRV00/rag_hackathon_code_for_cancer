"""Import .txt files from `source_of_truth` into the rag_documents table."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Iterable

# Ensure backend package is importable before loading application modules.
CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = CURRENT_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

for candidate in (BACKEND_DIR, PROJECT_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine  # type: ignore  # pylint: disable=wrong-import-position
from app.models import RagDocument  # type: ignore  # pylint: disable=wrong-import-position

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

SOURCE_DIR = BACKEND_DIR / "source_of_truth"


def ensure_database() -> None:
    """Create database tables if they are missing."""
    Base.metadata.create_all(bind=engine)


def read_text_file(path: Path) -> str:
    """Return the contents of a text file."""
    return path.read_text(encoding="utf-8").strip()


def build_title(path: Path, content: str) -> str:
    """Choose a title based on the first non-empty line or filename."""
    for line in content.splitlines():
        line = line.strip()
        if line:
            return line[:120]
    return path.stem


def ingest_document(session: Session, txt_path: Path, replace: bool) -> str:
    """Insert or update a RAG document based on the text file."""
    if not txt_path.exists():
        return f"[SKIP] Arquivo nao encontrado: {txt_path}"

    content = read_text_file(txt_path)
    if not content:
        return f"[SKIP] Arquivo vazio: {txt_path.name}"

    title = build_title(txt_path, content)
    tags = list({txt_path.parent.name, "txt"})

    existing = session.query(RagDocument).filter(RagDocument.title == title).one_or_none()
    if existing:
        if replace:
            existing.content = content
            existing.tags = tags
            session.add(existing)
            action = "ATUALIZADO"
        else:
            return f"[IGNORADO] Documento ja existe: {title}"
    else:
        doc = RagDocument(title=title, content=content, tags=tags)
        session.add(doc)
        action = "INSERIDO"

    session.commit()
    return f"[{action}] {title}"


def iter_text_files(directory: Path) -> Iterable[Path]:
    """Yield .txt files sorted by name."""
    if not directory.exists():
        return []
    return sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".txt")


def main(replace: bool = False) -> None:
    ensure_database()
    if not SOURCE_DIR.exists():
        SOURCE_DIR.mkdir(parents=True, exist_ok=True)
        logger.info("Diretorio %s criado. Adicione arquivos TXT e execute novamente.", SOURCE_DIR)
        return

    txt_files = list(iter_text_files(SOURCE_DIR))
    if not txt_files:
        logger.info("Nenhum arquivo TXT encontrado em %s.", SOURCE_DIR)
        return

    with SessionLocal() as session:
        for txt_path in txt_files:
            message = ingest_document(session, txt_path, replace=replace)
            logger.info(message)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Importa arquivos TXT para a base de documentos RAG.")
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Sobrescreve documentos existentes com o mesmo titulo.",
    )
    args = parser.parse_args()
    main(replace=args.replace)

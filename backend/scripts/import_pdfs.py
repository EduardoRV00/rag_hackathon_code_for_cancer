"""Import PDF files from `source_of_truth` into the rag_documents table."""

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

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine  # type: ignore  # pylint: disable=wrong-import-position
from app.models import RagDocument  # type: ignore  # pylint: disable=wrong-import-position

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

# Ensure backend/ is on sys.path so `app` package can be imported.
SOURCE_DIR = BACKEND_DIR / "source_of_truth"


def ensure_database() -> None:
    """Create database tables if they are missing."""
    Base.metadata.create_all(bind=engine)


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Return extracted text from the PDF, stripping empty lines."""
    reader = PdfReader(str(pdf_path))
    chunks: list[str] = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # pragma: no cover - depends on PDF structure
            logger.warning("Falha ao extrair texto da pagina %s (%s): %s", page_number, pdf_path.name, exc)
            text = ""
        text = text.strip()
        if text:
            chunks.append(text)
    return "\n\n".join(chunks).strip()


def build_title(pdf_path: Path, extracted_text: str) -> str:
    """Define title for the document using PDF metadata or filename fallback."""
    try:
        reader = PdfReader(str(pdf_path))
        metadata_title = (reader.metadata.title or "").strip()
    except Exception:  # pragma: no cover - defensive
        metadata_title = ""
    if metadata_title:
        return metadata_title
    if extracted_text:
        first_line = extracted_text.splitlines()[0][:120].strip()
        if first_line:
            return first_line
    return pdf_path.stem


def ingest_document(session: Session, pdf_path: Path, replace: bool) -> str:
    """Insert or update a RAG document based on the PDF content."""
    if not pdf_path.exists():
        return f"[SKIP] Arquivo nao encontrado: {pdf_path}"

    text = extract_text_from_pdf(pdf_path)
    if not text:
        return f"[SKIP] Nenhum texto extraido de {pdf_path.name}"

    title = build_title(pdf_path, text)
    tags = list({pdf_path.parent.name, "pdf"})

    existing = session.query(RagDocument).filter(RagDocument.title == title).one_or_none()
    if existing:
        if replace:
            existing.content = text
            existing.tags = tags
            session.add(existing)
            action = "ATUALIZADO"
        else:
            return f"[IGNORADO] Documento ja existe: {title}"
    else:
        doc = RagDocument(title=title, content=text, tags=tags)
        session.add(doc)
        action = "INSERIDO"
    session.commit()
    return f"[{action}] {title}"


def iter_pdf_files(directory: Path) -> Iterable[Path]:
    """Yield PDF files sorted by name."""
    if not directory.exists():
        return []
    return sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".pdf")


def main(replace: bool = False) -> None:
    ensure_database()
    if not SOURCE_DIR.exists():
        SOURCE_DIR.mkdir(parents=True, exist_ok=True)
        logger.info("Diretorio %s criado. Adicione arquivos PDF e execute novamente.", SOURCE_DIR)
        return

    pdf_files = list(iter_pdf_files(SOURCE_DIR))
    if not pdf_files:
        logger.info("Nenhum arquivo PDF encontrado em %s.", SOURCE_DIR)
        return

    with SessionLocal() as session:
        for pdf_path in pdf_files:
            message = ingest_document(session, pdf_path, replace=replace)
            logger.info(message)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Importa PDFs para a base de documentos RAG.")
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Sobrescreve documentos existentes com o mesmo titulo.",
    )
    args = parser.parse_args()
    main(replace=args.replace)

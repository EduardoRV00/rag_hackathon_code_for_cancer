"""Endpoints for the naive RAG assistant powered by OpenAI."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import RagDocument, User
from ..schemas import (
    RagDocumentCreate,
    RagDocumentRead,
    RagQueryRequest,
    RagQueryResponse,
    RagResultChunk,
    RagVoiceQueryResponse,
)
from ..services.rag import call_openai, guardrail_response, retrieve_context
from ..services.voice import encode_audio_base64, synthesize_speech, transcribe_audio

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/query", response_model=RagQueryResponse)
def query_rag(
    payload: RagQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    guard_answer = guardrail_response(payload.query)
    if guard_answer:
        return RagQueryResponse(answer=guard_answer, context=[])

    context = retrieve_context(db, payload.query)
    try:
        answer = call_openai(payload.query, context, current_user)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    return RagQueryResponse(
        answer=answer,
        context=[
            RagResultChunk(title=doc.title, score=score, excerpt=excerpt) for doc, score, excerpt in context
        ],
    )


@router.get("/documents", response_model=list[RagDocumentRead])
def list_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    docs = db.query(RagDocument).order_by(RagDocument.created_at.desc()).all()
    return docs


@router.post("/documents", response_model=RagDocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: RagDocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = RagDocument(title=payload.title, content=payload.content, tags=payload.tags)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.post("/voice", response_model=RagVoiceQueryResponse)
async def voice_chat(
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = await audio.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Arquivo de audio vazio.")

    transcript = await run_in_threadpool(transcribe_audio, data, audio.filename or "audio.webm")
    guard_answer = guardrail_response(transcript)
    if guard_answer:
        try:
            audio_bytes, content_type = await run_in_threadpool(synthesize_speech, guard_answer)
        except RuntimeError as exc:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

        return RagVoiceQueryResponse(
            transcript=transcript,
            answer=guard_answer,
            audio_base64=encode_audio_base64(audio_bytes),
            audio_content_type=content_type,
            context=[],
        )

    context = retrieve_context(db, transcript)

    try:
        answer = await run_in_threadpool(call_openai, transcript, context, current_user)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    try:
        audio_bytes, content_type = await run_in_threadpool(synthesize_speech, answer)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    return RagVoiceQueryResponse(
        transcript=transcript,
        answer=answer,
        audio_base64=encode_audio_base64(audio_bytes),
        audio_content_type=content_type,
        context=[
            RagResultChunk(title=doc.title, score=score, excerpt=excerpt) for doc, score, excerpt in context
        ],
    )

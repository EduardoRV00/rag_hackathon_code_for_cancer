"""User journey and gamification endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Content, User
from ..schemas import ContentCreate, ContentRead, JourneyProgressRequest, JourneySummary
from ..services import gamification

router = APIRouter(prefix="/journey", tags=["journey"])


@router.get("/", response_model=JourneySummary)
def get_journey_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    data = gamification.journey_summary(db, current_user)
    return JourneySummary(
        total_xp=data["total_xp"],
        current_category=data["current_category"],
        completed_contents=[ContentRead.model_validate(content) for content in data["completed_contents"]],
        available_contents=[ContentRead.model_validate(content) for content in data["available_contents"]],
    )


@router.get("/contents", response_model=list[ContentRead])
def list_contents(db: Session = Depends(get_db)):
    contents = db.query(Content).order_by(Content.created_at.desc()).all()
    return contents


@router.post("/contents", response_model=ContentRead, status_code=status.HTTP_201_CREATED)
def create_content(payload: ContentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing = db.query(Content).filter(Content.slug == payload.slug).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Slug ja cadastrado.")

    content = Content(
        slug=payload.slug,
        title=payload.title,
        short_description=payload.short_description,
        body=payload.body,
        xp_reward=payload.xp_reward,
        category=payload.category,
        tags=payload.tags,
    )
    db.add(content)
    db.commit()
    db.refresh(content)
    return content


@router.post("/progress", response_model=JourneySummary)
def register_progress(
    payload: JourneyProgressRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = db.query(Content).filter(Content.slug == payload.content_slug).first()
    if not content:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteudo nao encontrado.")

    gamification.register_content_access(db, current_user, content)
    db.commit()
    db.refresh(current_user)

    data = gamification.journey_summary(db, current_user)
    return JourneySummary(
        total_xp=data["total_xp"],
        current_category=data["current_category"],
        completed_contents=[ContentRead.model_validate(item) for item in data["completed_contents"]],
        available_contents=[ContentRead.model_validate(item) for item in data["available_contents"]],
    )

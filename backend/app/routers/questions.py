"""Question management and answer capture endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Question, User, UserAnswer
from ..schemas import AnswerCreate, AnswerRead, QuestionCreate, QuestionRead
from ..services.messaging import build_trigger_message, fire_and_forget, send_whatsapp_message

router = APIRouter(prefix="/questions", tags=["questions"])


@router.get("/", response_model=list[QuestionRead])
def list_questions(db: Session = Depends(get_db)):
    questions = db.query(Question).filter(Question.active.is_(True)).order_by(Question.id).all()
    return questions


@router.post("/", response_model=QuestionRead, status_code=status.HTTP_201_CREATED)
def create_question(payload: QuestionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing = db.query(Question).filter(Question.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Codigo ja utilizado.")

    question = Question(
        code=payload.code,
        text=payload.text,
        description=payload.description,
        trigger_tag=payload.trigger_tag,
        meta=payload.meta,
        active=payload.active,
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


@router.post("/answer", response_model=AnswerRead, status_code=status.HTTP_201_CREATED)
def answer_question(
    payload: AnswerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = db.query(Question).filter(Question.code == payload.question_code, Question.active.is_(True)).first()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pergunta nao encontrada.")

    answer = UserAnswer(
        user_id=current_user.id,
        question_id=question.id,
        answer_text=payload.answer_text,
        trigger_fired=bool(question.trigger_tag),
    )
    db.add(answer)
    db.commit()
    db.refresh(answer)

    if question.trigger_tag and current_user.phone_number:
        message = build_trigger_message(question.trigger_tag, payload.answer_text)
        fire_and_forget(send_whatsapp_message(current_user.phone_number, message))

    return answer

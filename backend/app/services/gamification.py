"""Gamification helpers for XP and categories."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import Content, User, UserContentProgress

GAMIFICATION_TIERS: list[tuple[str, int]] = [
    ("inicial", 0),
    ("engajado", 300),
    ("mentor", 800),
    ("lider", 1500),
]


def category_for_xp(xp: int) -> str:
    tier = GAMIFICATION_TIERS[0][0]
    for name, threshold in GAMIFICATION_TIERS:
        if xp >= threshold:
            tier = name
        else:
            break
    return tier


def award_xp(db: Session, user: User, xp_amount: int) -> User:
    user.xp = max(user.xp + xp_amount, 0)
    user.category = category_for_xp(user.xp)
    db.add(user)
    return user


def register_content_access(db: Session, user: User, content: Content) -> tuple[UserContentProgress, bool]:
    progress = (
        db.query(UserContentProgress)
        .filter(UserContentProgress.user_id == user.id, UserContentProgress.content_id == content.id)
        .one_or_none()
    )
    if progress:
        return progress, False

    progress = UserContentProgress(user_id=user.id, content_id=content.id, xp_awarded=content.xp_reward or 0)
    db.add(progress)
    award_xp(db, user, progress.xp_awarded)
    return progress, True


def journey_summary(db: Session, user: User) -> dict:
    completed = (
        db.query(Content)
        .join(UserContentProgress, Content.id == UserContentProgress.content_id)
        .filter(UserContentProgress.user_id == user.id)
        .all()
    )
    completed_ids = {content.id for content in completed}
    available = db.query(Content).filter(~Content.id.in_(completed_ids)).all() if completed_ids else db.query(Content).all()

    return {
        "total_xp": user.xp,
        "current_category": user.category,
        "completed_contents": completed,
        "available_contents": available,
    }

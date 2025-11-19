"""Pydantic models for API payloads."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None
    exp: int | None = None


class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None
    phone_number: str | None = None
    sex: str | None = None
    age: int | None = Field(default=None, ge=0, le=120)


class UserCreate(UserBase):
    password: str = Field(min_length=6)

    @field_validator("sex")
    @classmethod
    def normalize_sex(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        return normalized or None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(UserBase):
    id: int
    xp: int
    category: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuestionBase(BaseModel):
    code: str
    text: str
    description: str | None = None
    trigger_tag: str | None = None
    meta: dict[str, Any] | None = None
    active: bool = True


class QuestionCreate(QuestionBase):
    pass


class QuestionRead(QuestionBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnswerCreate(BaseModel):
    question_code: str
    answer_text: str


class AnswerRead(BaseModel):
    id: int
    question_id: int
    user_id: int
    answer_text: str
    trigger_fired: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContentBase(BaseModel):
    slug: str
    title: str
    short_description: str | None = None
    body: str | None = None
    xp_reward: int = 50
    category: str | None = None
    tags: list[str] | None = None


class ContentCreate(ContentBase):
    pass


class ContentRead(ContentBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JourneySummary(BaseModel):
    total_xp: int
    current_category: str
    completed_contents: list[ContentRead]
    available_contents: list[ContentRead]


class JourneyProgressRequest(BaseModel):
    content_slug: str


class RagQueryRequest(BaseModel):
    query: str


class RagResultChunk(BaseModel):
    title: str
    score: float
    excerpt: str


class RagQueryResponse(BaseModel):
    answer: str
    context: list[RagResultChunk]


class RagVoiceQueryResponse(BaseModel):
    transcript: str
    answer: str
    audio_base64: str
    audio_content_type: str = "audio/mpeg"
    context: list[RagResultChunk]


class RagDocumentBase(BaseModel):
    title: str
    content: str
    tags: list[str] | None = None


class RagDocumentCreate(RagDocumentBase):
    pass


class RagDocumentRead(RagDocumentBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

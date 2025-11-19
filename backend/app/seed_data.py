"""Initial data seeding for local development."""

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from .models import Content, Question, RagDocument

DEFAULT_QUESTIONS = [
    {
        "code": "q1_autocuidado",
        "text": "Como voce avalia seu nivel de energia hoje?",
        "description": "Pergunta diaria para monitorar bem-estar.",
        "trigger_tag": "encouragement",
    },
    {
        "code": "q2_alerta",
        "text": "Voce sentiu algum sintoma preocupante nas ultimas 24 horas?",
        "description": "Dispara alerta para equipe caso resposta seja afirmativa.",
        "trigger_tag": "alert_medical",
    },
]

DEFAULT_CONTENTS = [
    {
        "slug": "boas-vindas",
        "title": "Boas-vindas ao Code4Cancer",
        "short_description": "Entenda o proposito do aplicativo e como navegar.",
        "xp_reward": 50,
        "category": "introducao",
    },
    {
        "slug": "nutricao-oncologica",
        "title": "Guia rapido de nutricao oncologica",
        "short_description": "Dicas praticas de nutricao para o tratamento.",
        "xp_reward": 120,
        "category": "saude",
    },
]

DEFAULT_RAG_DOCUMENTS = [
    {
        "title": "Efeitos colaterais comuns da quimioterapia",
        "content": (
            "Nausea, fadiga e queda de cabelo sao efeitos comuns. Procure manter-se hidratado, "
            "comer em pequenas porcoes e informar a equipe medica sobre sintomas persistentes."
        ),
        "tags": ["quimioterapia", "efeitos-colaterais"],
    },
    {
        "title": "Direitos do paciente oncologico no Brasil",
        "content": (
            "Pacientes tem direito a atendimento pelo SUS, isencoes tributarias em alguns casos e "
            "transporte para tratamentos. Consulte a legislacao local e procure apoio juridico."
        ),
        "tags": ["direitos", "brasil"],
    },
]


def ensure_seed_data(db: Session) -> None:
    inspector = inspect(db.bind)
    columns = {column["name"] for column in inspector.get_columns("users")}
    alterations = []
    if "sex" not in columns:
        alterations.append(text("ALTER TABLE users ADD COLUMN sex VARCHAR(16)"))
    if "age" not in columns:
        alterations.append(text("ALTER TABLE users ADD COLUMN age INTEGER"))
    for statement in alterations:
        db.execute(statement)
    if alterations:
        db.commit()

    if db.query(Question).count() == 0:
        for data in DEFAULT_QUESTIONS:
            db.add(Question(**data))

    if db.query(Content).count() == 0:
        for data in DEFAULT_CONTENTS:
            db.add(Content(**data))

    if db.query(RagDocument).count() == 0:
        for data in DEFAULT_RAG_DOCUMENTS:
            db.add(RagDocument(**data))

    db.commit()

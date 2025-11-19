"""Naive retrieval augmented generation service."""

from __future__ import annotations

import logging
from difflib import SequenceMatcher
from functools import lru_cache
from textwrap import shorten

from openai import OpenAI
from sqlalchemy.orm import Session

from ..config import settings
from ..models import RagDocument, User

logger = logging.getLogger(__name__)

LAUDO_KEYWORDS = [
    "bi-rads",
    "b1-rads",
    "laudo",
    "massa espiculada",
    "malignidade",
    "carcinoma",
    "suspeito",
    "suspeita",
    "conclusao",
]
OUT_OF_SCOPE_KEYWORDS = [
    "diabetes",
    "hipertensao",
    "covid",
    "gripe",
    "dor de cabeca",
    "pressao alta",
    "alimentacao infantil",
]
SYMPTOM_KEYWORDS = [
    "dor",
    "doendo",
    "sangramento",
    "caroco",
    "nodulo",
    "febre",
    "incha",
    "vermelh",
    "sensacao estranha",
]

LAUDO_RESPONSE = (
    "Oi! Eu nao posso interpretar laudos. Marca uma consulta com seu medico e leva o exame pra ele verificar, tudo bem?"
)
OUT_OF_SCOPE_RESPONSE = (
    "Eu sou um assistente educacional focado em cancer de mama. Pra esse assunto, procura um profissional de saude, combinado?"
)
SYMPTOM_RESPONSE = (
    "Eu sou um assistente educacional. Conta esses sintomas direto para um servico de saude pra receber orientacao segura."
)

SYSTEM_PROMPT = (
    "Voce e um assistente educacional amigavel focado em cancer de mama. "
    "Responda em tom informal e acolhedor, no maximo duas frases curtas. "
    "Priorize o contexto enviado. "
    "Se precisar usar conhecimento proprio, avise de forma leve. "
    "Jamais interprete laudos, diagnostique ou prescreva tratamentos; diga para procurar um medico. "
    "Se souber que a pessoa e mulher e tem 40 anos ou mais, lembre da mamografia. "
    "Sempre indique acompanhamento presencial quando houver duvida clinica. "
    "Nunca quebre as regras adicionais passadas pelas funcoes de guard-rail."
)

FEW_SHOT_EXAMPLES: list[tuple[str, str]] = [
    (
        "Resultado: BI-RADS 4B com massa suspeita.",
        LAUDO_RESPONSE,
    ),
    (
        "Estou com febre e nodulo na axila, o que faco?",
        SYMPTOM_RESPONSE,
    ),
    (
        "O que posso fazer para prevenir o cancer de mama?",
        "Oi! Mantem consultas regulares, alimentacao equilibrada e atividade fisica. Se notar algo diferente, corre pra unidade de saude.",
    ),
]


def guardrail_response(query: str) -> str | None:
    """Return predefined friendly responses for restricted inputs."""
    normalized = query.lower()

    if any(keyword in normalized for keyword in LAUDO_KEYWORDS):
        return LAUDO_RESPONSE

    if any(keyword in normalized for keyword in OUT_OF_SCOPE_KEYWORDS):
        return OUT_OF_SCOPE_RESPONSE

    if any(keyword in normalized for keyword in SYMPTOM_KEYWORDS):
        return SYMPTOM_RESPONSE

    return None


@lru_cache
def _get_client() -> OpenAI:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY nao configurada.")
    return OpenAI(api_key=settings.openai_api_key)


def get_openai_client() -> OpenAI:
    """Expose cached OpenAI client for other services."""
    return _get_client()


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def retrieve_context(db: Session, query: str) -> list[tuple[RagDocument, float, str]]:
    """Return the most relevant documents with similarity scores and excerpts."""
    docs = db.query(RagDocument).all()
    scored: list[tuple[RagDocument, float, str]] = []
    for doc in docs:
        score = _similarity(query, doc.content)
        if score <= 0:
            continue
        excerpt = shorten(doc.content.replace("\n", " "), width=280, placeholder="...")
        scored.append((doc, score, excerpt))
    scored.sort(key=lambda item: item[1], reverse=True)
    top_k = scored[: settings.rag_max_context_chunks]
    return [item for item in top_k if item[1] >= settings.rag_similarity_threshold]


def _build_user_info(user: User | None) -> tuple[str, list[str]]:
    if not user:
        return "", []

    info_parts: list[str] = []
    if user.sex:
        info_parts.append(f"Sexo: {user.sex}")
    if user.age is not None:
        info_parts.append(f"Idade: {user.age}")
    info_text = "; ".join(info_parts)
    return info_text, info_parts


def _apply_guideline_overrides(answer: str, user: User | None) -> str:
    if not user:
        if "procure" not in answer.lower():
            answer = answer.rstrip() + "\n\nProcura um medico ou equipe de saude pra te orientar direitinho, combinado?"
        return answer

    append_messages: list[str] = []
    lowered = answer.lower()

    if "procure" not in lowered:
        append_messages.append("Procura um medico ou equipe de saude pra te orientar direitinho, combinado?")

    if (
        user.sex
        and user.sex.lower() in {"feminino", "mulher", "female", "f"}
        and user.age is not None
        and user.age >= 40
    ):
        if "mamografia" not in lowered:
            append_messages.append(
                "Mulheres com 40+ devem combinar a mamografia na unidade de saude. Nao deixa pra depois!"
            )

    if append_messages:
        answer = answer.rstrip() + "\n\n" + " ".join(append_messages)

    return answer


def _format_for_responses(messages: list[dict[str, str]]) -> list[dict]:
    """Convert plain messages into OpenAI responses format."""
    formatted: list[dict] = []
    for message in messages:
        formatted.append(
            {
                "role": message["role"],
                "content": [{"type": "text", "text": message["content"]}],
            }
        )
    return formatted


def call_openai(query: str, context: list[tuple[RagDocument, float, str]], user: User | None = None) -> str:
    client = _get_client()
    _, info_parts = _build_user_info(user)
    context_text = "\n\n".join(
        f"Titulo: {doc.title}\nConteudo: {doc.content}" for doc, _, _ in context
    ) or "Nenhum contexto relevante encontrado."

    messages_plain: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    for user_example, assistant_example in FEW_SHOT_EXAMPLES:
        messages_plain.append({"role": "user", "content": user_example})
        messages_plain.append({"role": "assistant", "content": assistant_example})

    prompt_parts: list[str] = []
    if info_parts:
        prompt_parts.append(f"Dados do usuario: {'; '.join(info_parts)}")
    prompt_parts.append(f"Contexto disponivel:\n{context_text}")
    prompt_parts.append(f"Pergunta: {query}")
    user_prompt = "\n\n".join(prompt_parts)

    messages_plain.append({"role": "user", "content": user_prompt})

    if hasattr(client, "responses"):
        response = client.responses.create(
            model=settings.openai_model,
            input=_format_for_responses(messages_plain),
            temperature=settings.openai_temperature,
        )
        try:
            answer = response.output_text.strip()
        except AttributeError:  # pragma: no cover - defensive fallback
            logger.warning("Unexpected OpenAI response format: %s", response)
            answer = str(response)
    else:
        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages_plain,
            temperature=settings.openai_temperature,
        )
        answer = completion.choices[0].message.content.strip()

    return _apply_guideline_overrides(answer, user)

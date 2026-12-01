"""Generation step of the RAG pipeline: build the grounded prompt, call the LLM."""

from pathlib import Path

from sage.domain.qa.models import Chunk, Message
from sage.integrations.llm.generate import generate_text

_PROMPT_TEMPLATE = (Path(__file__).parent / "prompts" / "answer_prompt.txt").read_text(
    encoding="utf-8"
)

_NO_DOCUMENTS_CONTEXT = "Nessun documento disponibile (base di conoscenza non ancora popolata o non configurata)."
_NO_HISTORY = "(nessuna: è la prima domanda di questa conversazione)"

_STYLE_TEMPLATE = (
    "ISTRUZIONI DI STILE per la risposta (hanno la precedenza su ogni altra indicazione "
    "sul formato della risposta):\n{persona}\n\n"
)

_ROLE_LABELS = {"user": "Utente", "assistant": "Sage"}


def format_history(history: list[Message]) -> str:
    if not history:
        return _NO_HISTORY
    return "\n".join(f"{_ROLE_LABELS.get(m.role, m.role)}: {m.text}" for m in history)


def build_prompt(
    question: str,
    chunks: list[Chunk],
    history: list[Message] | None = None,
    persona_instructions: str | None = None,
) -> str:
    context = (
        "\n\n".join(f"[{chunk.source}] {chunk.text}" for chunk in chunks)
        if chunks
        else _NO_DOCUMENTS_CONTEXT
    )
    style = (
        _STYLE_TEMPLATE.format(persona=persona_instructions.strip())
        if persona_instructions
        else ""
    )
    return _PROMPT_TEMPLATE.format(
        context=context,
        history=format_history(history or []),
        style=style,
        question=question,
    )


async def generate_answer(
    question: str,
    chunks: list[Chunk],
    history: list[Message] | None = None,
    persona_instructions: str | None = None,
) -> str:
    prompt = build_prompt(question, chunks, history, persona_instructions)
    return await generate_text(prompt)

"""Il prompt deve contenere cronologia e istruzioni del personaggio."""

from datetime import UTC, datetime

from sage.domain.qa.generation import build_prompt
from sage.domain.qa.models import Chunk, Message


def test_prompt_without_extras():
    prompt = build_prompt("Domanda?", [Chunk("1", "Testo", "a.md", None, 0)])
    assert "[a.md] Testo" in prompt
    assert "nessuna" in prompt
    assert "ISTRUZIONI DI STILE" not in prompt
    assert "Domanda: Domanda?" in prompt


def test_prompt_with_history_and_persona():
    now = datetime.now(UTC)
    history = [Message("user", "Mi chiamo Marco", now), Message("assistant", "Ciao Marco", now)]
    prompt = build_prompt("Come mi chiamo?", [], history, "Parla come un pirata")
    assert "Utente: Mi chiamo Marco" in prompt
    assert "Sage: Ciao Marco" in prompt
    assert "ISTRUZIONI DI STILE" in prompt and "Parla come un pirata" in prompt
    assert prompt.index("Mi chiamo Marco") < prompt.index("Domanda: Come mi chiamo?")

"""Test di POST /api/ask: validazione dei parametri, personaggi, memoria e basi di conoscenza.

Nessuna chiamata a GCP: Firestore, Cloud Storage e Vertex AI sono sostituiti da finti in memoria.
"""

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from sage.domain.qa.models import Chunk, Message
from sage.webapp.apis.qa import service
from sage.webapp.app import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def fakes(monkeypatch):
    monkeypatch.setenv("SAGE_PROJECT_ID", "test-project")
    memory: dict[str, list[Message]] = {}
    calls = {"collections": [], "prompts": [], "personas": []}

    def load_messages(cid):
        return list(memory.get(cid, []))

    def save_exchange(cid, question, asked_at, answer, answered_at):
        memory.setdefault(cid, []).extend(
            [Message("user", question, asked_at), Message("assistant", answer, answered_at)]
        )

    async def retrieve(question, collection=None):
        calls["collections"].append(collection)
        return [Chunk("c-0", "testo", f"doc-di-{collection}.md", "Sezione", 0)]

    async def generate(question, chunks, history=None, persona_instructions=None):
        calls["prompts"].append((question, list(history or []), persona_instructions))
        return f"risposta a: {question}"

    def read_persona(persona):
        calls["personas"].append(persona)
        return f"istruzioni di {persona}"

    monkeypatch.setattr(service, "load_messages", load_messages)
    monkeypatch.setattr(service, "save_exchange", save_exchange)
    monkeypatch.setattr(service, "retrieve_relevant_chunks", retrieve)
    monkeypatch.setattr(service, "generate_answer", generate)
    monkeypatch.setattr(service, "read_persona_instructions", read_persona)
    monkeypatch.setattr(service, "log_question", lambda *a, **k: None)
    return calls


def ask(**body):
    return client.post("/api/ask", json=body)


def test_response_format_unchanged():
    response = ask(question="ciao", conversation_id="c1")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"answer", "sources"}
    assert body["sources"][0] == {"source": "doc-di-chunks.md", "section": "Sezione", "chunk_index": 0}


def test_conversation_id_is_required():
    assert ask(question="ciao").status_code == 400


@pytest.mark.parametrize("body", [{"persona": "napoleone"}, {"knowledge": "altro"}, {"persona": ""}])
def test_invalid_optional_values_give_400(body):
    assert ask(question="ciao", conversation_id="c1", **body).status_code == 400


def test_invalid_conversation_id_gives_400():
    assert ask(question="ciao", conversation_id="a/b").status_code == 400


@pytest.mark.parametrize("persona", ["dante", "telegrafico", "pirata"])
def test_persona_instructions_are_passed_to_generation(persona, fakes):
    assert ask(question="ciao", conversation_id="c1", persona=persona).status_code == 200
    assert fakes["personas"] == [persona]
    assert fakes["prompts"][0][2] == f"istruzioni di {persona}"


def test_without_persona_nothing_is_read(fakes):
    ask(question="ciao", conversation_id="c1")
    assert fakes["personas"] == []
    assert fakes["prompts"][0][2] is None


def test_memory_is_per_conversation(fakes):
    ask(question="Mi chiamo Marco", conversation_id="a")
    ask(question="Come mi chiamo?", conversation_id="a")
    ask(question="Come mi chiamo?", conversation_id="b")

    second_in_a = fakes["prompts"][1][1]
    assert [m.text for m in second_in_a] == ["Mi chiamo Marco", "risposta a: Mi chiamo Marco"]
    assert fakes["prompts"][2][1] == []


def test_knowledge_selects_collection_and_sources(fakes):
    default = ask(question="q", conversation_id="c1").json()
    gcp = ask(question="q", conversation_id="c1", knowledge="gcp").json()
    sage = ask(question="q", conversation_id="c1", knowledge="sage").json()

    assert fakes["collections"] == ["chunks", "chunks_gcp", "chunks"]
    assert default["sources"][0]["source"] == "doc-di-chunks.md"
    assert gcp["sources"][0]["source"] == "doc-di-chunks_gcp.md"
    assert sage["sources"][0]["source"] == "doc-di-chunks.md"


def test_messages_are_ordered_by_time(fakes):
    ask(question="uno", conversation_id="c1")
    ask(question="due", conversation_id="c1")
    history = fakes["prompts"][1][1]
    times = [m.created_at for m in history]
    assert times == sorted(times) and all(t.tzinfo == UTC for t in times)
    assert isinstance(times[0], datetime)

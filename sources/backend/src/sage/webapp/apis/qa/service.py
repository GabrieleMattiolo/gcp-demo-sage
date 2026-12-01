"""Orchestrates retrieval-augmented answering for a single question, with conversation memory."""

import asyncio
import time
from datetime import UTC, datetime

from google.api_core.exceptions import GoogleAPICallError

from sage.domain.qa.exceptions import SageError
from sage.domain.qa.generation import generate_answer
from sage.domain.qa.options import collection_for
from sage.domain.qa.retrieval import retrieve_relevant_chunks
from sage.integrations.bigquery.question_log import log_question
from sage.integrations.firestore.conversations import load_messages, save_exchange
from sage.integrations.storage.instructions import read_persona_instructions
from sage.webapp.apis.qa.schemas import AskRequest, AskResponse, SourceChunk


async def ask_question(request: AskRequest) -> AskResponse:
    start = time.monotonic()

    # 1. Memoria: tutti i messaggi precedenti di QUESTA conversazione (ordinati per created_at).
    try:
        history = await asyncio.to_thread(load_messages, request.conversation_id)
    except GoogleAPICallError as exc:
        raise SageError(f"Impossibile leggere la conversazione da Firestore: {exc}") from exc

    # 2. Personaggio: se richiesto, le istruzioni si leggono da Cloud Storage a ogni richiesta.
    persona_instructions = None
    if request.persona:
        persona_instructions = await asyncio.to_thread(
            read_persona_instructions, request.persona
        )

    # 3. Base di conoscenza: si cerca solo nella collection scelta (chunks o chunks_gcp).
    collection = collection_for(request.knowledge_or_default)
    chunks = await retrieve_relevant_chunks(request.question, collection)

    asked_at = datetime.now(UTC)
    answer = await generate_answer(request.question, chunks, history, persona_instructions)
    answered_at = datetime.now(UTC)

    # 4. Si salvano domanda e risposta SOLO dopo aver generato la risposta: la domanda
    # corrente non finisce quindi nella cronologia letta al punto 1.
    try:
        await asyncio.to_thread(
            save_exchange, request.conversation_id, request.question, asked_at, answer, answered_at
        )
    except GoogleAPICallError as exc:
        raise SageError(f"Impossibile salvare la conversazione su Firestore: {exc}") from exc

    latency_ms = int((time.monotonic() - start) * 1000)
    # Cloud Run only guarantees CPU while a request is in flight, so the analytics write is
    # awaited here instead of being a fire-and-forget background task.
    await asyncio.to_thread(log_question, request.question, chunks, latency_ms)

    return AskResponse(
        answer=answer,
        sources=[
            SourceChunk(source=chunk.source, section=chunk.section, chunk_index=chunk.chunk_index)
            for chunk in chunks
        ],
    )

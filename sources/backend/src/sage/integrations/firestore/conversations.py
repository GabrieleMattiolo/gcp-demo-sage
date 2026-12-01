"""Memoria delle conversazioni su Firestore.

Struttura:
    conversations/{conversation_id}                  (un documento per conversazione)
        messages/{id automatico}                     role, text, created_at
"""

from datetime import datetime

from sage.domain.qa.models import Message
from sage.integrations.firestore.client import get_firestore_client

CONVERSATIONS = "conversations"
MESSAGES = "messages"


def load_messages(conversation_id: str) -> list[Message]:
    """Tutti i messaggi della conversazione, in ordine di created_at."""
    docs = (
        get_firestore_client()
        .collection(CONVERSATIONS)
        .document(conversation_id)
        .collection(MESSAGES)
        .order_by("created_at")
        .stream()
    )
    messages = []
    for doc in docs:
        data = doc.to_dict()
        messages.append(
            Message(role=data["role"], text=data["text"], created_at=data["created_at"])
        )
    return messages


def save_exchange(
    conversation_id: str,
    question: str,
    asked_at: datetime,
    answer: str,
    answered_at: datetime,
) -> None:
    """Salva domanda e risposta in un'unica scrittura atomica."""
    client = get_firestore_client()
    conversation = client.collection(CONVERSATIONS).document(conversation_id)
    batch = client.batch()
    # Il documento della conversazione ha un campo, così esiste davvero (e non è solo il
    # "genitore" implicito della subcollection, che le query non elencano).
    batch.set(conversation, {"updated_at": answered_at}, merge=True)
    batch.set(
        conversation.collection(MESSAGES).document(),
        {"role": "user", "text": question, "created_at": asked_at},
    )
    batch.set(
        conversation.collection(MESSAGES).document(),
        {"role": "assistant", "text": answer, "created_at": answered_at},
    )
    batch.commit()

"""Domain model for a retrieved document chunk."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Chunk:
    id: str
    text: str
    source: str
    section: str | None
    chunk_index: int


@dataclass(frozen=True)
class Message:
    """Un messaggio della conversazione, salvato in conversations/{id}/messages."""

    role: str  # "user" oppure "assistant"
    text: str
    created_at: datetime

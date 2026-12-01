"""Request/response models for POST /api/ask."""

from pydantic import BaseModel, Field, field_validator

from sage.domain.qa.options import DEFAULT_KNOWLEDGE, KNOWLEDGE_BASES, PERSONAS


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    # Obbligatorio: stringa scelta da chi chiama. Stesso id = stessa conversazione.
    conversation_id: str = Field(min_length=1, max_length=200)
    # Facoltativi: un valore non ammesso dà errore 400 (vedi handler in app.py).
    persona: str | None = None
    knowledge: str | None = None

    @field_validator("conversation_id")
    @classmethod
    def _conversation_id_usable_as_document_id(cls, value: str) -> str:
        # Il conversation_id diventa l'id di un documento Firestore: "/" non è ammesso,
        # "." e ".." nemmeno, e gli id che iniziano e finiscono con "__" sono riservati.
        if "/" in value or value in (".", "..") or (value.startswith("__") and value.endswith("__")):
            raise ValueError("conversation_id non valido: non può contenere '/'")
        return value

    @field_validator("persona")
    @classmethod
    def _persona_known(cls, value: str | None) -> str | None:
        if value is not None and value not in PERSONAS:
            raise ValueError(f"persona deve essere una tra: {', '.join(PERSONAS)}")
        return value

    @field_validator("knowledge")
    @classmethod
    def _knowledge_known(cls, value: str | None) -> str | None:
        if value is not None and value not in KNOWLEDGE_BASES:
            raise ValueError(f"knowledge deve essere uno tra: {', '.join(KNOWLEDGE_BASES)}")
        return value

    @property
    def knowledge_or_default(self) -> str:
        return self.knowledge or DEFAULT_KNOWLEDGE


class SourceChunk(BaseModel):
    source: str
    section: str | None = None
    chunk_index: int


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]

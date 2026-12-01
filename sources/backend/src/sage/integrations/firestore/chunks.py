"""Letture e scritture sulle collection dei chunk (`chunks` e `chunks_gcp`): ricerca vettoriale
a ogni richiesta e scritture usate da utils/ingest_documents.py per popolare la base.

Ogni funzione accetta il nome della collection; se omesso si usa quella della base "sage".
"""

from google.cloud.firestore_v1.base_query import FieldFilter
from google.cloud.firestore_v1.base_vector_query import DistanceMeasure
from google.cloud.firestore_v1.vector import Vector

from sage.config import get_app_config
from sage.domain.qa.models import Chunk
from sage.integrations.firestore.client import get_firestore_client

_BATCH_SIZE = 400


def _collection(name: str | None):
    return get_firestore_client().collection(name or get_app_config().firestore_collection)


def find_nearest_chunks(embedding: list[float], collection: str | None = None) -> list[Chunk]:
    """I `top_k` chunk più vicini all'embedding. Serve un indice vettoriale sul campo
    `embedding` di QUELLA collection, con la stessa dimensione dei vettori (768)."""
    query = _collection(collection).find_nearest(
        vector_field="embedding",
        query_vector=Vector(embedding),
        distance_measure=DistanceMeasure.COSINE,
        limit=get_app_config().top_k,
    )
    chunks = []
    for doc in query.stream():
        data = doc.to_dict()
        chunks.append(
            Chunk(
                id=doc.id,
                text=data["text"],
                source=data["source"],
                section=data.get("section"),
                chunk_index=data["chunk_index"],
            )
        )
    return chunks


def delete_chunks_for_source(source: str, collection: str | None = None) -> None:
    """Elimina i chunk esistenti di un documento, così rilanciare l'ingestione è sicuro."""
    client = get_firestore_client()
    query = _collection(collection).where(filter=FieldFilter("source", "==", source))
    batch = client.batch()
    pending = 0
    for doc in query.stream():
        batch.delete(doc.reference)
        pending += 1
        if pending == _BATCH_SIZE:
            batch.commit()
            batch = client.batch()
            pending = 0
    if pending:
        batch.commit()


def add_chunk(
    chunk_id: str,
    text: str,
    embedding: list[float],
    source: str,
    section: str | None,
    chunk_index: int,
    collection: str | None = None,
) -> None:
    _collection(collection).document(chunk_id).set(
        {
            "text": text,
            "embedding": Vector(embedding),
            "source": source,
            "section": section,
            "chunk_index": chunk_index,
        }
    )

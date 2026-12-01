"""Embedding di un testo con Vertex AI (Google Gen AI SDK, `embed_content`).

Lo stesso modello va usato sia per indicizzare i documenti sia per la domanda; la dimensione
del vettore (768 per text-embedding-004) deve coincidere con quella dell'indice di Firestore.
"""

from google.genai import types

from sage.config import get_app_config
from sage.integrations.llm.client import get_genai_regional_client
from sage.integrations.llm.retry import call_with_backoff


def embed_text(text: str) -> list[float]:
    config = get_app_config()
    client = get_genai_regional_client()

    def _call():
        return client.models.embed_content(
            model=config.embedding_model,
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=config.embedding_dimension),
        )

    response = call_with_backoff(_call)
    return list(response.embeddings[0].values)

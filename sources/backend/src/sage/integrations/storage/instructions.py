"""Lettura dei file di istruzioni dei personaggi da Cloud Storage.

Il file viene riletto a ogni richiesta (non è messo in cache): così una modifica al file nel
bucket ha effetto subito, senza ridistribuire il servizio.
"""

from functools import lru_cache

from google.api_core.exceptions import GoogleAPICallError
from google.cloud import storage

from sage.config import get_app_config
from sage.domain.qa.exceptions import SageError


@lru_cache
def get_storage_client() -> storage.Client:
    return storage.Client(project=get_app_config().project_id)


def read_persona_instructions(persona: str) -> str:
    """Restituisce il contenuto di gs://<bucket-istruzioni>/<persona>.md."""
    bucket_name = get_app_config().instructions_bucket
    blob = get_storage_client().bucket(bucket_name).blob(f"{persona}.md")
    try:
        return blob.download_as_text(encoding="utf-8")
    except GoogleAPICallError as exc:
        raise SageError(
            f"Impossibile leggere le istruzioni '{persona}' da gs://{bucket_name}: {exc}"
        ) from exc

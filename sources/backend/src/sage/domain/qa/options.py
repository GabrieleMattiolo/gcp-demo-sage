"""Valori ammessi per i parametri facoltativi di POST /api/ask."""

from sage.config import get_app_config

# Personaggi: ognuno corrisponde a un file <persona>.md nel bucket delle istruzioni.
PERSONAS = ("dante", "telegrafico", "pirata")

# Basi di conoscenza: ognuna corrisponde a una collection Firestore con il suo indice vettoriale.
KNOWLEDGE_BASES = ("sage", "gcp")
DEFAULT_KNOWLEDGE = "sage"


def collection_for(knowledge: str) -> str:
    config = get_app_config()
    if knowledge == "gcp":
        return config.firestore_collection_gcp
    return config.firestore_collection

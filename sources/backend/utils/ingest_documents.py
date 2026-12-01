"""Standalone script: chunk the markdown documents in data/ and load them into Firestore.

This is the only ingestion utility in the project. It both computes chunk embeddings and
upserts them into Firestore using the same schema the API queries at request time (see
sage/integrations/firestore/chunks.py) — students query the resulting collection, they
don't need to build this pipeline themselves.

Usage:
    uv run python utils/ingest_documents.py [--data-dir data] [--collection chunks]

    # base di conoscenza "gcp" (collection chunks_gcp, la collection chunks non viene toccata):
    uv run python utils/ingest_documents.py --data-dir data_gcp --collection chunks_gcp

Re-running is safe: each file's existing chunks are deleted and re-written, so editing a
document and re-running the script keeps Firestore in sync with data/.
"""

import argparse
import logging
from pathlib import Path

import sage  # noqa: F401  (triggers the .env bootstrap in sage/__init__.py)
from sage.config import get_app_config
from sage.domain.qa.chunking import split_into_chunks
from sage.integrations.firestore.chunks import add_chunk, delete_chunks_for_source
from sage.integrations.llm.embeddings import embed_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ingest_documents")


def ingest_file(path: Path, collection: str) -> int:
    config = get_app_config()
    source = path.name
    text = path.read_text(encoding="utf-8")
    chunks = split_into_chunks(text, max_chars=config.chunk_max_chars)

    delete_chunks_for_source(source, collection)

    for chunk in chunks:
        embedding = embed_text(chunk.text)
        add_chunk(
            chunk_id=f"{source}-{chunk.chunk_index}",
            text=chunk.text,
            embedding=embedding,
            source=source,
            section=chunk.section,
            chunk_index=chunk.chunk_index,
            collection=collection,
        )

    log.info("Indicizzato %s in %s: %d chunk", source, collection, len(chunks))
    return len(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data", help="Cartella con i file .md da indicizzare")
    parser.add_argument(
        "--collection",
        default=None,
        help="Collection Firestore di destinazione (default: SAGE_FIRESTORE_COLLECTION, cioè chunks)",
    )
    args = parser.parse_args()
    collection = args.collection or get_app_config().firestore_collection

    data_dir = Path(args.data_dir)
    # README.md documents the data/ folder itself for students, it's not course content.
    md_files = sorted(p for p in data_dir.glob("*.md") if p.name.lower() != "readme.md")
    if not md_files:
        log.warning("Nessun file .md trovato in %s", data_dir)
        return

    total_chunks = sum(ingest_file(path, collection) for path in md_files)
    log.info("Completato: %d file, %d chunk totali", len(md_files), total_chunks)


if __name__ == "__main__":
    main()

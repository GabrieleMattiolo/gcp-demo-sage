"""Generazione del testo con Gemini su Vertex AI (Google Gen AI SDK, `generate_content`)."""

from google.genai import errors

from sage.config import get_app_config
from sage.domain.qa.exceptions import SageError
from sage.integrations.llm.client import get_genai_client
from sage.integrations.llm.retry import acall_with_backoff


async def generate_text(prompt: str) -> str:
    config = get_app_config()
    client = get_genai_client()

    async def _call():
        return await client.aio.models.generate_content(model=config.chat_model, contents=prompt)

    try:
        response = await acall_with_backoff(_call)
    except errors.APIError as exc:
        raise SageError(f"Errore del modello {config.chat_model}: {exc}") from exc
    return response.text or ""

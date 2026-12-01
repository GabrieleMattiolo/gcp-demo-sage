"""FastAPI app instance for Sage."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sage.webapp.apis.health.router import router as health_router
from sage.webapp.apis.qa.router import router as qa_router

# Cloud Run collects container stdout/stderr as logs: without an explicit level, Python's
# root logger defaults to WARNING and INFO-level messages (e.g. "question logged to
# BigQuery") would silently never be emitted, even though the code path ran fine.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(
    title="Sage",
    description="Assistente Q&A RAG del corso ITS ICT GCP, con memoria di conversazione "
    "(conversation_id), personaggi (persona) e due basi di conoscenza (knowledge).",
)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Parametri mancanti o con valori non ammessi (persona, knowledge, ...): errore 400."""
    detail = [
        {"loc": [str(part) for part in err["loc"]], "msg": err["msg"], "type": err["type"]}
        for err in exc.errors()
    ]
    return JSONResponse(status_code=400, content={"detail": detail})


app.include_router(health_router)
app.include_router(qa_router, prefix="/api")

import logging
import os
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

from assistant import answer, AssistantUnavailable
from db import init_db, save_question, get_history

logger = logging.getLogger("faq")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(key: str | None = Security(api_key_header)):
    expected = os.environ.get("API_KEY", "")
    if not expected or not key or not secrets.compare_digest(
        key.encode(), expected.encode()
    ):
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


@asynccontextmanager
async def lifespan(app):
    try:
        init_db()
    except Exception as error:
        logger.warning("Database not ready: %s", type(error).__name__)
    yield


app = FastAPI(title="FAQ Assistant", lifespan=lifespan)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class Answer(BaseModel):
    answer: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=Answer, dependencies=[Depends(require_api_key)])
def ask_question(body: Question):
    try:
        reply = answer(body.question)
    except AssistantUnavailable:
        raise HTTPException(
            status_code=503,
            detail="The assistant is busy. Please try again shortly.",
        )
    try:
        save_question(body.question, reply)
    except Exception as error:
        logger.warning("Could not save question: %s", type(error).__name__)
    return Answer(answer=reply)


@app.get("/history", dependencies=[Depends(require_api_key)])
def history(limit: int = Query(10, ge=1, le=50)):
    try:
        return get_history(limit)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="The database is not available.",
        )
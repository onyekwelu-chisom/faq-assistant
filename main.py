import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from assistant import answer, AssistantUnavailable
from db import init_db, save_question, get_history

logger = logging.getLogger("faq")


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


@app.post("/ask", response_model=Answer)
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


@app.get("/history")
def history(limit: int = Query(10, ge=1, le=50)):
    try:
        return get_history(limit)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="The database is not available.",
        )
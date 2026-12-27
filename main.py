from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from assistant import answer, AssistantUnavailable

app = FastAPI(title="FAQ Assistant")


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
        return Answer(answer=answer(body.question))
    except AssistantUnavailable:
        raise HTTPException(
            status_code=503,
            detail="The assistant is busy. Please try again shortly.",
        )
import os

import psycopg


def _connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)


def init_db():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS questions (
                id SERIAL PRIMARY KEY,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )


def save_question(question, answer):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO questions (question, answer) VALUES (%s, %s)",
            (question, answer),
        )


def get_history(limit=10):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, question, answer, created_at "
            "FROM questions ORDER BY id DESC LIMIT %s",
            (limit,),
        ).fetchall()
    return [
        {
            "id": row[0],
            "question": row[1],
            "answer": row[2],
            "created_at": row[3].isoformat(),
        }
        for row in rows
    ]
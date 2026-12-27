from fastapi.testclient import TestClient

import main
from assistant import AssistantUnavailable

client = TestClient(main.app, headers={"X-API-Key": "test-key"})
anonymous = TestClient(main.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_returns_answer(monkeypatch):
    monkeypatch.setattr(main, "answer", lambda question: "500,000 HUF")
    response = client.post("/ask", json={"question": "How much is the fee?"})
    assert response.status_code == 200
    assert response.json() == {"answer": "500,000 HUF"}


def test_empty_question_is_rejected():
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 422


def test_too_long_question_is_rejected():
    response = client.post("/ask", json={"question": "a" * 501})
    assert response.status_code == 422


def test_missing_question_is_rejected():
    response = client.post("/ask", json={})
    assert response.status_code == 422


def test_busy_assistant_returns_503(monkeypatch):
    def busy(question):
        raise AssistantUnavailable()

    monkeypatch.setattr(main, "answer", busy)
    response = client.post("/ask", json={"question": "Hello?"})
    assert response.status_code == 503
    assert "busy" in response.json()["detail"]


def test_history_returns_rows(monkeypatch):
    rows = [{"id": 1, "question": "Q", "answer": "A", "created_at": "2026-12-27T10:00:00+00:00"}]
    monkeypatch.setattr(main, "get_history", lambda limit: rows)
    response = client.get("/history")
    assert response.status_code == 200
    assert response.json() == rows


def test_history_returns_503_when_database_is_down(monkeypatch):
    def broken(limit):
        raise RuntimeError("database down")

    monkeypatch.setattr(main, "get_history", broken)
    response = client.get("/history")
    assert response.status_code == 503


def test_history_limit_is_validated():
    response = client.get("/history?limit=0")
    assert response.status_code == 422


def test_ask_still_answers_when_saving_fails(monkeypatch):
    def broken(question, reply):
        raise RuntimeError("database down")

    monkeypatch.setattr(main, "answer", lambda question: "500,000 HUF")
    monkeypatch.setattr(main, "save_question", broken)
    response = client.post("/ask", json={"question": "How much is the fee?"})
    assert response.status_code == 200
    assert response.json() == {"answer": "500,000 HUF"}
    

def test_ask_requires_api_key():
    response = anonymous.post("/ask", json={"question": "Hello?"})
    assert response.status_code == 401


def test_ask_rejects_wrong_api_key():
    response = anonymous.post(
        "/ask", json={"question": "Hello?"}, headers={"X-API-Key": "wrong"}
    )
    assert response.status_code == 401


def test_history_requires_api_key():
    response = anonymous.get("/history")
    assert response.status_code == 401


def test_health_is_public():
    response = anonymous.get("/health")
    assert response.status_code == 200
from fastapi.testclient import TestClient

import main
from assistant import AssistantUnavailable

client = TestClient(main.app)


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
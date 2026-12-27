from fastapi.testclient import TestClient

import main
from ratelimit import RateLimiter

client = TestClient(main.app, headers={"X-API-Key": "test-key"})


def test_limiter_allows_again_after_the_window():
    now = [1000.0]
    limiter = RateLimiter(2, 60, clock=lambda: now[0])
    assert limiter.check("k") == 0
    assert limiter.check("k") == 0
    assert limiter.check("k") > 0
    now[0] += 61
    assert limiter.check("k") == 0


def test_ask_is_rate_limited_per_minute(monkeypatch):
    monkeypatch.setattr(main, "answer", lambda question: "ok")
    monkeypatch.setattr(main.limiter_minute, "max_requests", 2)
    for _ in range(2):
        assert client.post("/ask", json={"question": "Hi?"}).status_code == 200
    response = client.post("/ask", json={"question": "Hi?"})
    assert response.status_code == 429
    assert int(response.headers["retry-after"]) >= 1


def test_ask_has_a_daily_limit(monkeypatch):
    monkeypatch.setattr(main, "answer", lambda question: "ok")
    monkeypatch.setattr(main.limiter_day, "max_requests", 1)
    assert client.post("/ask", json={"question": "Hi?"}).status_code == 200
    assert client.post("/ask", json={"question": "Hi?"}).status_code == 429


def test_health_is_not_rate_limited(monkeypatch):
    monkeypatch.setattr(main.limiter_minute, "max_requests", 1)
    for _ in range(5):
        assert client.get("/health").status_code == 200
import pytest


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-key")


@pytest.fixture(autouse=True)
def reset_rate_limits():
    import main

    main.limiter_minute.hits.clear()
    main.limiter_day.hits.clear()
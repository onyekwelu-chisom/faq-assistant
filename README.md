# FAQ Assistant

A small API that answers customer questions using only a company's own FAQ,
built with FastAPI and the Gemini API. If the answer is not in the FAQ,
it says so instead of making something up.

![Tests](https://github.com/onyekwelu-chisom/faq-assistant/actions/workflows/tests.yml/badge.svg)

## Features

- Answers questions from a plain text FAQ file (`faq.txt`)
- Refuses to invent answers outside the FAQ
- Understands misspellings and loosely worded questions
- Retries failed AI calls and falls back to a second model
- Input validation, a `/health` endpoint and automated tests
- Runs in Docker, with tests run automatically on GitHub Actions

## Run it locally

```bash
git clone https://github.com/onyekwelu-chisom/faq-assistant.git
cd faq-assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_key_here" > .env
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs and try the `/ask` endpoint.

## Run it with Docker

```bash
docker build -t faq-assistant .
docker run --rm --env-file .env -p 8001:8000 faq-assistant
```

## Example

Request:

```json
{"question": "How much is the reservation fee?"}
```

Response:

```json
{"answer": "The reservation fee is 500,000 HUF, and it is deducted from the final price!"}
```

## Authentication

`/ask` and `/history` require an `X-API-Key` header. Set `API_KEY` in your `.env`:

```bash
curl -X POST http://127.0.0.1:8001/ask \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_key" \
  -d '{"question": "How much is the reservation fee?"}'
```

`/health` is public.

## Rate limiting

`/ask` allows 10 requests per minute and 300 per day by default. Over the limit,
the API returns `429` with a `Retry-After` header. Change the limits in `.env`:

```
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_DAY=300
```

## Run the tests

```bash
pytest -v
```

## Use your own FAQ

Replace the contents of `faq.txt` with your business's questions and answers.
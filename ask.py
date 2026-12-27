import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=20000))

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


def ask(question):
    for model in MODELS:
        for attempt in range(1, 4):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=question,
                )
                return response.text
            except errors.ClientError as error:
                return f"Problem with the request: {error}"
            except Exception:
                wait = 2 ** attempt
                print(f"{model} not responding (try {attempt}/3). Waiting {wait}s...")
                time.sleep(wait)
    return "All models are busy right now. Try again in a few minutes."


question = input("Ask me anything: ")
print(ask(question))

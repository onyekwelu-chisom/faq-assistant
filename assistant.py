import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=20000))

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
FAQ_PATH = Path(__file__).parent / "faq.txt"


class AssistantUnavailable(Exception):
    """Raised when no model could give an answer."""


def load_faq():
    return FAQ_PATH.read_text(encoding="utf-8")


def build_instructions(faq):
    return (
        "You are a helpful assistant for a real estate company.\n"
        "Answer the customer's question using ONLY the FAQ below.\n"
        "If the answer is not in the FAQ, say: "
        "\"I don't have that information. Please contact our team.\"\n"
        "Keep answers short and friendly.\n\n"
        "FAQ:\n" + faq
    )


INSTRUCTIONS = build_instructions(load_faq())


def answer(question):
    config = types.GenerateContentConfig(system_instruction=INSTRUCTIONS)
    for model in MODELS:
        for attempt in range(1, 3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=question,
                    config=config,
                )
                return response.text
            except Exception as error:
                print(f"{model} failed (try {attempt}/2): {type(error).__name__}")
                time.sleep(2 ** attempt)
    raise AssistantUnavailable("No model could answer.")
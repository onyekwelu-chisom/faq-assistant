import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=20000))

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]


def load_faq(path="faq.txt"):
    with open(path, encoding="utf-8") as file:
        return file.read()


def build_instructions(faq):
    return (
        "You are a helpful assistant for a real estate company.\n"
        "Answer the customer's question using ONLY the FAQ below.\n"
        "If the answer is not in the FAQ, say: "
        "\"I don't have that information. Please contact our team.\"\n"
        "Keep answers short and friendly.\n\n"
        "FAQ:\n" + faq
    )


def ask(question, instructions):
    config = types.GenerateContentConfig(system_instruction=instructions)
    for model in MODELS:
        for attempt in range(1, 3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=question,
                    config=config,
                )
                return response.text
            except errors.ClientError as error:
                return f"Problem with the request: {error}"
            except Exception as error:
                wait = 2 ** attempt
                print(f"{model} failed (try {attempt}/2): {type(error).__name__}")
                time.sleep(wait)
    return "All models are busy right now. Try again in a few minutes."


faq = load_faq()
instructions = build_instructions(faq)

question = input("Ask me anything: ")
print(ask(question, instructions))

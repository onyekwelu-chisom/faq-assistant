from assistant import answer, AssistantUnavailable

question = input("Ask me anything: ")
try:
    print(answer(question))
except AssistantUnavailable:
    print("All models are busy right now. Try again in a few minutes.")
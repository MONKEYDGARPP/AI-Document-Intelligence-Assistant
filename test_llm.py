
from backend.llm import generate_response

question = "Explain what an employee leave policy is."

answer = generate_response(question)

print("\nQUESTION:")
print(question)

print("\nAI RESPONSE:")
print(answer)

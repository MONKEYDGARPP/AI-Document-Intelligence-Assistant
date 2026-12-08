
from backend.llm import generate_response

context = """
Sample employee policy document.

1. Employees receive 12 casual leaves annually.
2. Employees receive 10 sick leaves annually.
3. Work from home requires manager approval.
4. Reimbursement requests must be submitted within 30 days.
"""

question = "How many casual leaves do employees receive?"

prompt = f"""
Document information:
{context}

Question: {question}

Find the number of casual leaves in the document.

Answer using this exact format:
Employees receive [number] casual leaves annually.

Do not say information is missing because the answer is
provided in the document.
"""

answer = generate_response(prompt)

print("\nQUESTION:", question)
print("\nLLM ANSWER:", answer)

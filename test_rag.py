
from backend.rag_pipeline import answer_question


question =  "What is the company's annual employee bonus?"

result = answer_question(question)


print("\nQUESTION:")
print(question)

print("\nAI GENERATED ANSWER:")
print(result["answer"])

print("\nSOURCE DOCUMENTS:")

for source in result["sources"]:

    print("\n--------------------------")

    print("Page:", source["page_number"])

    print("Chunk ID:", source["chunk_id"])

    print("Similarity:", source["similarity"])

    print("Text:", source["text"])

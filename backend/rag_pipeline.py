import re

from backend.embeddings import (
    load_embedding_model,
    generate_embeddings
)

from backend.vector_store import (
    load_vector_store,
    search_vectors
)

from backend.llm import generate_response


# Load the embedding model once
embedding_model = load_embedding_model()


# Load the saved FAISS database
index, metadata = load_vector_store()

def update_vector_store(new_index, new_metadata):
    global index, metadata

    index = new_index
    metadata = new_metadata


def answer_question(question):

    # 1. Convert the question into an embedding
    query_embedding = generate_embeddings(
        [question],
        embedding_model
    )[0]

    # 2. Retrieve relevant chunks from FAISS
    results = search_vectors(
        query_embedding,
        index,
        metadata,
        top_k=3
    )

    # 3. Check whether any results were retrieved
    if not results:
        return {
            "answer": "No relevant information was found.",
            "sources": []
        }

    # 4. Prepare the document context
    context_parts = []

    for result in results:
        chunk = result["metadata"]

        context_parts.append(
            chunk["text"]
        )

    context = "\n\n".join(context_parts)

    # Separate numbered policy statements onto new lines
    context = re.sub(
        r"\s+(?=\d+\.)",
        "\n",
        context
    )

    # 5. Construct a simple prompt
    
    
    prompt = f"""
    You are an AI assistant that answers questions
    about employee documents.

    DOCUMENT INFORMATION:
    {context}

    USER QUESTION:
    {question}

    INSTRUCTIONS:

    1. Read all the document information carefully.
    2. Identify every relevant fact related to the question.
    3. If the question asks about total leave,
    include all available leave categories.
    4. If the document mentions multiple leave types,
    list each type separately.
    5. Calculate a total only when the document
    provides separate entitlements that can be added.
    6. Clearly explain any calculation.
    7. Never describe an entitlement as a maximum
    unless the document explicitly says maximum.
    8. Never invent information.
    9. If information is genuinely missing,
    say that the document does not contain it.
    10. Mention the relevant page number.

    Provide a clear and complete answer.

    ANSWER:
    """



    print("\n========== PROMPT SENT TO LLM ==========")
    print(prompt)
    print("========================================\n")
    # 6. Generate the answer using Ollama
    answer = generate_response(prompt)

    # 7. Prepare source information
    sources = []

    for result in results:
        chunk = result["metadata"]

        sources.append({
            "page_number": chunk["page_number"],
            "chunk_id": chunk["chunk_id"],
            "similarity": round(result["score"], 4),
            "text": chunk["text"]
        })

    return {
        "answer": answer,
        "sources": sources
    }

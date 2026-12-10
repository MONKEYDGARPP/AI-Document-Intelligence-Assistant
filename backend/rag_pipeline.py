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
    You are an accurate document question-answering assistant.

    DOCUMENT INFORMATION:
    {context}

    USER QUESTION:
    {question}

    STRICT INSTRUCTIONS:

    1. Identify exactly what information the user is asking for.

    2. Answer only the specific question asked.

    3. Do not include unrelated information from the document.

    4. If the user asks about a specific topic, such as bonus,
    answer only using information about that topic.

    5. If the document does not contain the requested information,
    respond exactly:
    The document does not contain this information.

    6. Do not use information about other topics as a substitute
    for missing information.

    7. Do not calculate or introduce additional facts unless
    the question requires that calculation.

    8. Never invent facts.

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

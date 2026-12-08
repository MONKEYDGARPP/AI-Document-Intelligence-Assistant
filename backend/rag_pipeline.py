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
    Document information:

    {context}

    Question: {question}

    Find the exact answer to the question in the document.

    Answer directly using the information provided.
    Do not say information is missing when it is present.
    Do not invent information.

    Keep the answer to one sentence.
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


from backend.document_loader import extract_pdf_text

from backend.text_splitter import (
    clean_text,
    split_text_into_chunks
)

from backend.embeddings import (
    load_embedding_model,
    generate_embeddings
)

from backend.vector_store import (
    create_vector_store,
    save_vector_store,
    load_vector_store,
    search_vectors
)


# STEP 1: PDF location
pdf_path = "uploads/employee_policy.pdf"


# STEP 2: Extract PDF text
pages = extract_pdf_text(pdf_path)


# STEP 3: Clean and split document
all_chunks = []

for page in pages:

    cleaned_text = clean_text(page["text"])

    chunks = split_text_into_chunks(
        cleaned_text,
        chunk_size=80,
        overlap=15,
        page_number=page["page_number"]
    )

    all_chunks.extend(chunks)


if not all_chunks:
    raise ValueError("No text chunks were generated.")


# STEP 4: Extract chunk text
chunk_texts = [
    chunk["text"] for chunk in all_chunks
]


# STEP 5: Load embedding model
model = load_embedding_model()


# STEP 6: Generate document embeddings
embeddings = generate_embeddings(
    chunk_texts,
    model
)


# STEP 7: Create FAISS index
index = create_vector_store(
    all_chunks,
    embeddings
)


# STEP 8: Save index and metadata
save_vector_store(
    index,
    all_chunks
)


# STEP 9: Load saved vector store
index, metadata = load_vector_store()


# STEP 10: Ask a question
question = "How many sick leaves do employees receive?"


# STEP 11: Generate question embedding
query_embedding = generate_embeddings(
    [question],
    model
)[0]


# STEP 12: Search relevant chunks
results = search_vectors(
    query_embedding,
    index,
    metadata,
    top_k=3
)


# STEP 13: Display search results
print("\nQUESTION:", question)

print("\nRETRIEVED DOCUMENT CHUNKS:")

for result in results:

    print("\n-------------------------")

    print("Similarity:", round(result["score"], 4))

    print("Chunk ID:", result["metadata"]["chunk_id"])

    print("Page:", result["metadata"]["page_number"])

    print("Text:", result["metadata"]["text"])

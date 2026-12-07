
from backend.document_loader import extract_pdf_text
from backend.text_splitter import (
    clean_text,
    split_text_into_chunks
)
from backend.embeddings import (
    load_embedding_model,
    generate_embeddings
)

# PDF location
pdf_path = "uploads/employee_policy.pdf"

# Extract PDF text
pages = extract_pdf_text(pdf_path)

all_chunks = []

# Process every PDF page
for page in pages:

    cleaned_text = clean_text(page["text"])

    chunks = split_text_into_chunks(
        cleaned_text,
        chunk_size=150,
        overlap=30,
        page_number=page["page_number"]
    )

    all_chunks.extend(chunks)


# Extract only the text from chunks
chunk_texts = [
    chunk["text"] for chunk in all_chunks
]

# Load embedding model
model = load_embedding_model()

# Generate embeddings
embeddings = generate_embeddings(
    chunk_texts,
    model
)

# Display results
print("\nTotal chunks:", len(all_chunks))

print("Embedding shape:", embeddings.shape)

for index, chunk in enumerate(all_chunks):

    print("\nChunk ID:", chunk["chunk_id"])

    print("Page:", chunk["page_number"])

    print("Text:", chunk["text"])

    print("Vector dimensions:", len(embeddings[index]))

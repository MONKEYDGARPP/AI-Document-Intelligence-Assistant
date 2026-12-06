
from backend.document_loader import extract_pdf_text
from backend.text_splitter import (
    clean_text,
    split_text_into_chunks
)

# Step 1: PDF location
pdf_path = "uploads/employee_policy.pdf"

# Step 2: Extract PDF text
pages = extract_pdf_text(pdf_path)

all_chunks = []

# Step 3: Process every page
for page in pages:

    page_number = page["page_number"]
    raw_text = page["text"]

    # Step 4: Clean extracted text
    cleaned_text = clean_text(raw_text)

    # Step 5: Split text into chunks
    chunks = split_text_into_chunks(
        cleaned_text,
        chunk_size=100,
        overlap=20,
        page_number=page_number
    )

    all_chunks.extend(chunks)


# Step 6: Display results
print("\nTOTAL CHUNKS:", len(all_chunks))

for chunk in all_chunks:

    print("\n----------------------")

    print("Chunk ID:", chunk["chunk_id"])
    print("Page:", chunk["page_number"])
    print("Text:", chunk["text"])

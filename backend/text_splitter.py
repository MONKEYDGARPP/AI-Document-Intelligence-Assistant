
import re


def clean_text(text):

    # Normalize Windows and Unix line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around line breaks
    text = re.sub(r" *\n *", "\n", text)

    # Replace excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove spaces at the beginning and end
    text = text.strip()

    return text




def split_text_into_chunks(
    text,
    chunk_size=500,
    overlap=80,
    page_number=None
):

    # Validate chunk settings
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    # Convert text into individual words
    words = text.split()

    chunks = []

    # Calculate the movement between chunks
    step = chunk_size - overlap

    # Divide words into chunks
    for start in range(0, len(words), step):

        end = start + chunk_size

        chunk_words = words[start:end]

        # Convert words back into a string
        chunk_text = " ".join(chunk_words)

        # Store chunk information
        chunks.append({
            "chunk_id": len(chunks) + 1,
            "page_number": page_number,
            "text": chunk_text,
            "start_word": start,
            "end_word": min(end, len(words))
        })

    return chunks

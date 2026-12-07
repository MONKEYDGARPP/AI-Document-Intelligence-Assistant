
import faiss
import numpy as np
import json

from pathlib import Path


# Create FAISS index
def create_vector_store(chunks, embeddings):

    # Convert embeddings into float32 NumPy array
    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    # Check whether vectors and chunks match
    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if len(embeddings) == 0:
        raise ValueError("No embeddings provided.")

    # Get vector dimensions
    dimension = embeddings.shape[1]

    # Create FAISS index using inner product
    index = faiss.IndexFlatIP(dimension)

    # Add vectors to FAISS
    index.add(embeddings)

    print("FAISS vector store created successfully!")

    return index


# Save FAISS index and metadata
def save_vector_store(
    index,
    chunks,
    index_path="vector_db/index.faiss",
    metadata_path="vector_db/metadata.json"
):

    index_path = Path(index_path)
    metadata_path = Path(metadata_path)

    # Create directory if it doesn't exist
    index_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save FAISS index
    faiss.write_index(index, str(index_path))

    # Save corresponding chunk metadata
    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4, ensure_ascii=False)

    print("Vector store saved successfully!")


# Load saved FAISS index and metadata
def load_vector_store(
    index_path="vector_db/index.faiss",
    metadata_path="vector_db/metadata.json"
):

    index_path = Path(index_path)
    metadata_path = Path(metadata_path)

    if not index_path.exists():
        raise FileNotFoundError("FAISS index not found.")

    if not metadata_path.exists():
        raise FileNotFoundError("Metadata file not found.")

    # Load FAISS index
    index = faiss.read_index(str(index_path))

    # Load metadata
    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    if index.ntotal != len(metadata):
        raise ValueError(
            "FAISS index and metadata are out of sync."
        )

    print("Vector store loaded successfully!")

    return index, metadata


# Search for relevant document chunks
def search_vectors(
    query_embedding,
    index,
    metadata,
    top_k=3
):

    if index.ntotal == 0:
        return []

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    # Convert query embedding to float32
    query_embedding = np.asarray(
        query_embedding,
        dtype=np.float32
    )

    # FAISS expects a 2D array
    query_embedding = query_embedding.reshape(1, -1)

    # Search for the most similar vectors
    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    # Retrieve matching metadata
    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            "score": float(score),
            "metadata": metadata[idx]
        })

    return results

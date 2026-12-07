
from backend.embeddings import (
    load_embedding_model,
    generate_embeddings,
    calculate_similarity
)

# Three example sentences
sentences = [
    "I love machine learning",
    "I enjoy studying artificial intelligence",
    "I like eating pizza"
]

# Load the embedding model
model = load_embedding_model()

# Generate embeddings
embeddings = generate_embeddings(sentences, model)

# Display embedding information
print("\nEmbedding shape:", embeddings.shape)

# Compare sentence 1 and sentence 2
similarity_1 = calculate_similarity(
    embeddings[0],
    embeddings[1]
)

# Compare sentence 1 and sentence 3
similarity_2 = calculate_similarity(
    embeddings[0],
    embeddings[2]
)

print("\nSimilarity between sentence 1 and 2:", similarity_1)

print("Similarity between sentence 1 and 3:", similarity_2)

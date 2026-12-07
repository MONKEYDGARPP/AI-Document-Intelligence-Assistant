from sentence_transformers import SentenceTransformer,util

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def load_embedding_model():
    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)
    print("Embedding model loaded successfully.")

    return model

def generate_embeddings(texts,model):

    #convert the input texts to embeddings vecters
    embeddings = model.encode(
        texts,
        convert_to_numpy = True,
        normalize_embeddings = True,
        show_progress_bar = True
    )

    return embeddings

def calculate_similarity(embedding1, embedding2):
    # Calculate cosine similarity between two embeddings
    similarity = util.cos_sim(embedding1, embedding2)
    return similarity.item()


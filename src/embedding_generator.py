from sentence_transformers import SentenceTransformer
from document_loader import load_all_documents
from text_preprocessor import chunk_documents
import os
import json

# Load the pre-trained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded successfully!")


# Load and chunk documents
documents = load_all_documents("data/raw")
chunks = chunk_documents(documents)

# Extract chunk content
texts = [chunk["content"] for chunk in chunks]

# Generate embeddings
embeddings = model.encode(texts)

print("Total chunks:", len(chunks))
print("Total embeddings:", len(embeddings))
print("Dimensions per embedding:", len(embeddings[0]))

# Associate each embedding with its chunk
embedded_chunks = []

for chunk, embedding in zip(chunks, embeddings):
    embedded_chunks.append({
        "content": chunk["content"],
        "metadata": chunk["metadata"],
        "embedding": embedding.tolist()
    })

print("\nFirst embedded chunk:")
print("Content:", embedded_chunks[0]["content"])
print("Metadata:", embedded_chunks[0]["metadata"])
print("Embedding dimensions:", len(embedded_chunks[0]["embedding"]))

# Create embeddings directory
os.makedirs("data/embeddings", exist_ok=True)

# Save embedded chunks
with open("data/embeddings/embedded_chunks.json", "w") as file:
    json.dump(embedded_chunks, file, indent=4)

print("\nEmbedded chunks saved successfully!")

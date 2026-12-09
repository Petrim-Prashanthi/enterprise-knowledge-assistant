import faiss
import numpy as np
import json
import os
from sentence_transformers import CrossEncoder

# Load embedded chunks
with open("data/embeddings/embedded_chunks.json", "r") as file:
    embedded_chunks = json.load(file)

# Extract embedding vectors
embeddings = np.array(
    [chunk["embedding"] for chunk in embedded_chunks],
    dtype="float32"
)

# Normalize embeddings
faiss.normalize_L2(embeddings)

# Create FAISS index
dimension = embeddings.shape[1]
index = faiss.IndexFlatIP(dimension)

# Add embeddings to index
index.add(embeddings)

print("FAISS index created successfully!")
print("Total vectors stored:", index.ntotal)
print("Vector dimensions:", dimension)

os.makedirs("data/vector_store", exist_ok=True)

# Save FAISS index
faiss.write_index(
    index,
    "data/vector_store/faiss_index.bin"
)

print("\nFAISS index saved successfully!")

# Load saved FAISS index
loaded_index = faiss.read_index(
    "data/vector_store/faiss_index.bin"
)

print("\nSaved index loaded successfully!")
print("Total vectors:", loaded_index.ntotal)

def search_vectors(query_embedding, index, embedded_chunks, top_k=3):

    # Convert query embedding into NumPy array
    query_vector = np.array(
        [query_embedding],
        dtype="float32"
    )

    # Normalize query vector
    faiss.normalize_L2(query_vector)

    # Search FAISS index
    scores, indices = index.search(query_vector, top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):
        results.append({
            "content": embedded_chunks[idx]["content"],
            "metadata": embedded_chunks[idx]["metadata"],
            "similarity_score": float(score)
        })

    return results

def rerank_results(query, results, reranker):

    # Create query-document pairs
    pairs = [
        [query, result["content"]]
        for result in results
    ]

    # Get relevance scores
    scores = reranker.predict(pairs)

    # Attach scores to results
    for result, score in zip(results, scores):
        result["rerank_score"] = float(score)

    # Sort by relevance score
    reranked_results = sorted(
        results,
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    return reranked_results

def filter_relevant_results(results, top_k=1):

    if not results:
        return []

    return results[:top_k]

    best_score = results[0]["rerank_score"]

    relevant_results = [
        result for result in results
        if best_score - result["rerank_score"] <= score_gap
    ]

    return relevant_results

def filter_by_department(embedded_chunks, department):

    filtered_chunks = []

    for chunk in embedded_chunks:
        if chunk["metadata"]["department"] == department:
            filtered_chunks.append(chunk)

    return filtered_chunks

hr_chunks = filter_by_department(
    embedded_chunks,
    department="HR"
)

def get_embeddings(chunks):

    embeddings = np.array(
        [chunk["embedding"] for chunk in chunks],
        dtype="float32"
    )

    return embeddings

if __name__ == "__main__":

    for chunk in hr_chunks[:3]:
        print("\nContent:", chunk["content"])
        print("Department:", chunk["metadata"]["department"])

    hr_embeddings = get_embeddings(hr_chunks)

    faiss.normalize_L2(hr_embeddings)

    hr_index = faiss.IndexFlatIP(hr_embeddings.shape[1])

    hr_index.add(hr_embeddings)

    print("\nHR FAISS index created successfully!")
    print("HR vectors stored:", hr_index.ntotal)

    # Load embedding model for this test
    model = SentenceTransformer("all-MiniLM-L6-v2")

    query = "How many paid leaves can employees take?"
    query_embedding = model.encode(query)

    hr_results = search_vectors(
        query_embedding,
        hr_index,
        hr_chunks,
        top_k=3
    )

    print("\nHR Search Results:")

    for result in hr_results:
        print("\nContent:", result["content"])
        print("Department:", result["metadata"]["department"])
        print("Similarity Score:", result["similarity_score"])

    # Load Cross-Encoder model
    reranker = CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    print("Cross-Encoder model loaded successfully!")

    reranked_results = rerank_results(
        query,
        hr_results,
        reranker
    )

    print("\nReranked Results:")

    for result in reranked_results:
        print("\nContent:", result["content"])
        print("Department:", result["metadata"]["department"])
        print("FAISS Score:", result["similarity_score"])
        print("Rerank Score:", result["rerank_score"])
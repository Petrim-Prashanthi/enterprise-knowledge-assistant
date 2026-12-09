from src.vector_store import search_vectors
from sentence_transformers import SentenceTransformer
import faiss
from rank_bm25 import BM25Okapi
from src.vector_store import (
    search_vectors,
    index,
    embedded_chunks
)
from sentence_transformers import CrossEncoder
from src.vector_store import (
    search_vectors,
    index,
    embedded_chunks,
    filter_by_department,
    get_embeddings
)
from src.bm25_search import (
    search_bm25,
    tokenize,
    embedded_chunks as bm25_chunks
)


model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded successfully!")
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

print("Cross-Encoder model loaded successfully!")
def build_department_index(department):

    # Filter chunks by department
    department_chunks = filter_by_department(
        embedded_chunks,
        department
    )

    # Extract embeddings for filtered chunks
    department_embeddings = get_embeddings(
        department_chunks
    )

    # Normalize embeddings
    faiss.normalize_L2(department_embeddings)

    # Create department-specific FAISS index
    department_index = faiss.IndexFlatIP(
        department_embeddings.shape[1]
    )

    department_index.add(department_embeddings)

    print(f"{department} chunks retrieved: {len(department_chunks)}")

    return department_index, department_chunks
def build_department_bm25_index(department):

    # Filter chunks by department
    department_chunks = [
        chunk for chunk in bm25_chunks
        if chunk["metadata"]["department"].lower()
        == department.lower()
    ]

    # Tokenize filtered documents
    tokenized_corpus = [
        tokenize(chunk["content"])
        for chunk in department_chunks
    ]

    # Create department-specific BM25 index
    department_bm25 = BM25Okapi(tokenized_corpus)

    print(
        f"{department} BM25 chunks: {len(department_chunks)}"
    )

    return department_bm25, department_chunks
def search_department_bm25(
    query,
    department_bm25,
    department_chunks,
    top_k=5
):
    tokenized_query = tokenize(query)

    scores = department_bm25.get_scores(tokenized_query)

    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:
        result = department_chunks[index].copy()
        result["bm25_score"] = float(scores[index])
        results.append(result)

    return results
def reciprocal_rank_fusion(
    dense_results,
    sparse_results,
    k=60
):
    """
    Combine dense and sparse retrieval rankings using RRF.
    """

    fused_results = {}

    # Process dense and sparse rankings
    for results in [dense_results, sparse_results]:

        for rank, result in enumerate(results, start=1):

            metadata = result["metadata"]

            chunk_key = (
                metadata["document_id"],
                metadata["chunk_id"]
            )

            if chunk_key not in fused_results:
                fused_results[chunk_key] = result.copy()
                fused_results[chunk_key]["rrf_score"] = 0.0

            fused_results[chunk_key]["rrf_score"] += (
                1 / (k + rank)
            )

    # Sort by combined RRF score
    ranked_results = sorted(
        fused_results.values(),
        key=lambda x: x["rrf_score"],
        reverse=True
    )

    return ranked_results

def hybrid_search(query, department, top_k=5):

    # Build department-specific dense index
    department_index, department_chunks = build_department_index(
        department
    )

    # Build department-specific sparse index
    department_bm25, bm25_chunks = build_department_bm25_index(
        department
    )

    # Generate query embedding
    query_embedding = model.encode(query)

    # Dense retrieval
    dense_results = search_vectors(
        query_embedding,
        department_index,
        department_chunks,
        top_k=top_k
    )

    # Sparse retrieval
    sparse_results = search_department_bm25(
        query,
        department_bm25,
        bm25_chunks,
        top_k=top_k
    )

    # Combine rankings
    hybrid_results = reciprocal_rank_fusion(
        dense_results,
        sparse_results
    )

    return hybrid_results[:top_k]

def rerank_hybrid_results(query, results):

    pairs = [
        [query, result["content"]]
        for result in results
    ]

    scores = reranker.predict(pairs)

    for result, score in zip(results, scores):
        result["rerank_score"] = float(score)

    reranked_results = sorted(
        results,
        key=lambda x: (
            x["rerank_score"],
            x["rrf_score"]
        ),
        reverse=True
    )

    return reranked_results

if __name__ == "__main__":

    query = "Who approves production access requests?"
    results = hybrid_search(
        query,
        department="IT",
        top_k=5
    )

    reranked_results = rerank_hybrid_results(
    query,
    results
)

    print("\nReranked Hybrid Search Results:")

    for rank, result in enumerate(reranked_results, start=1):

        print(f"\nRank: {rank}")
        print("Document ID:", result["metadata"]["document_id"])
        print("Content:", result["content"])
        print("RRF Score:", result["rrf_score"])
        print("Rerank Score:", result["rerank_score"])

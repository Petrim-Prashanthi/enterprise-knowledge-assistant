from sentence_transformers import SentenceTransformer
from src.llm_client import rewrite_query
from src.conversation_memory import ConversationMemory
from src.vector_store import search_vectors, index, embedded_chunks
from sentence_transformers import CrossEncoder
from src.vector_store import rerank_results
from src.llm_client import generate_rag_answer
from src.llm_client import generate_citations
from src.llm_client import verify_grounding
from src.vector_store import filter_relevant_results
from src.hybrid_search import (
    hybrid_search,
    rerank_hybrid_results
)

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Query embedding model loaded successfully!")

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

print("Reranker loaded successfully!")

memory = ConversationMemory()

def process_query(current_query,department,conversation_memory=None):
    if conversation_memory is None:
        conversation_memory = memory

    # Retrieve previous conversation history
    history = conversation_memory.get_history()

    # Rewrite query using conversation history
    rewritten_query = rewrite_query(
    history,
    current_query
)
    
    conversation_memory.add_message("user", current_query)
    

    results = hybrid_search(
    rewritten_query,
    department=department,
    top_k=5
)

    reranked_results = rerank_hybrid_results(
    rewritten_query,
    results
)
    print("\nRewritten Query:", rewritten_query)
    print("\nRetrieved and Reranked Results:")

    for result in reranked_results:
        print("\nDocument:", result["metadata"]["document_id"])
        print("Content:", result["content"][:250])
        print("RRF Score:", result["rrf_score"])
        print("Rerank Score:", result["rerank_score"])
    relevant_results = filter_relevant_results(
    reranked_results,
    top_k=5
)
    if relevant_results:

        answer = generate_rag_answer(
            rewritten_query,
            relevant_results
        )
        print("\nGenerated Answer Before Verification:", answer)
        grounding_result = verify_grounding(
            answer,
            relevant_results
        )

        print("\nGrounding Result:", grounding_result)

        if grounding_result != "SUPPORTED":
            answer = (
                "I don't have enough information "
                "to provide a reliable answer."
            )

    else:
        answer = (
            "I don't have enough relevant information "
            "to answer this question."
        )
        grounding_result = "NOT_CHECKED"

    conversation_memory.add_message("assistant", answer)

    citations = generate_citations(relevant_results)

    return (
        rewritten_query,
        relevant_results,
        answer,
        citations,
        grounding_result
    )

if __name__ == "__main__":

    # Add previous conversation
    memory.add_message(
    "user",
    "What is the employee leave policy?"
)

    memory.add_message(
    "assistant",
    "Employees are eligible for 20 paid leave days annually."
)
    # Process follow-up question
    current_query = "How many days are allowed?"

    rewritten_query, results, answer, citations, grounding_result = process_query(
    current_query,department="HR"
)
    print("\nOriginal Query:", current_query)
    print("Rewritten Query:", rewritten_query)
    

    print("\nReranked Results:")

    for result in results:
        print("\nContent:", result["content"])
        print("Metadata:", result["metadata"])
        print("RRF Score:", result["rrf_score"])
        print("Rerank Score:", result["rerank_score"])

        print("\nUpdated Conversation History:")
    for message in memory.get_history():
        print(message["role"], ":", message["content"])

        print("\nFinal Answer:")
        print(answer)
        print("\nGrounding Status:")
        print(grounding_result)

        print("\nSources:")

    for citation in citations:
        print(citation)

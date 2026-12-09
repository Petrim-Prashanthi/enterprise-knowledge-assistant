
import json
from pathlib import Path

from src.hybrid_search import (
    model,
    build_department_index,
    build_department_bm25_index,
    search_department_bm25,
    reciprocal_rank_fusion,
    hybrid_search,
    rerank_hybrid_results
)

from src.vector_store import search_vectors


# Project paths
EVALUATION_DIR = Path(__file__).parent

DATASET_PATH = EVALUATION_DIR / "evaluation_dataset.json"
RESULTS_PATH = EVALUATION_DIR / "evaluation_results.json"


# Load evaluation dataset
with open(DATASET_PATH, "r", encoding="utf-8") as file:
    evaluation_dataset = json.load(file)


# Load saved evaluation results
with open(RESULTS_PATH, "r", encoding="utf-8") as file:
    evaluation_results = json.load(file)


# Map saved rewritten queries to question IDs
rewritten_queries = {
    result["question_id"]: result["rewritten_query"]
    for result in evaluation_results
}


print("Evaluation questions loaded:", len(evaluation_dataset))
print("Saved rewritten queries loaded:", len(rewritten_queries))


def run_basic_vector_search():

    experiment_results = []

    for case in evaluation_dataset:

        question = case["question"]
        department = case["department"]

        # Build department-specific FAISS index
        department_index, department_chunks = (
            build_department_index(department)
        )

        # Generate embedding from original question
        query_embedding = model.encode(question)

        # Perform dense vector retrieval
        retrieved_results = search_vectors(
            query_embedding,
            department_index,
            department_chunks,
            top_k=5
        )

        # Extract unique document IDs
        retrieved_document_ids = list({
            result["metadata"]["document_id"]
            for result in retrieved_results
        })

        experiment_results.append({
            "question_id": case["question_id"],
            "question": question,
            "department": department,
            "retrieved_document_ids": retrieved_document_ids,
            "relevant_document_ids": case["relevant_document_ids"],
            "question_type": case["question_type"]
        })

    return experiment_results


def run_hybrid_search():

    experiment_results = []

    for case in evaluation_dataset:

        question = case["question"]
        department = case["department"]

        # Perform hybrid retrieval using original question
        retrieved_results = hybrid_search(
            question,
            department=department,
            top_k=5
        )

        # Extract unique document IDs
        retrieved_document_ids = list({
            result["metadata"]["document_id"]
            for result in retrieved_results
        })

        experiment_results.append({
            "question_id": case["question_id"],
            "question": question,
            "department": department,
            "retrieved_document_ids": retrieved_document_ids,
            "relevant_document_ids": case["relevant_document_ids"],
            "question_type": case["question_type"]
        })

    return experiment_results


def run_hybrid_reranking():

    experiment_results = []

    for case in evaluation_dataset:

        question = case["question"]
        department = case["department"]

        # Initial hybrid retrieval
        retrieved_results = hybrid_search(
            question,
            department=department,
            top_k=5
        )

        # Rerank retrieved chunks
        reranked_results = rerank_hybrid_results(
            question,
            retrieved_results
        )

        # Extract unique document IDs
        retrieved_document_ids = list({
            result["metadata"]["document_id"]
            for result in reranked_results[:5]
        })

        experiment_results.append({
            "question_id": case["question_id"],
            "question": question,
            "department": department,
            "retrieved_document_ids": retrieved_document_ids,
            "relevant_document_ids": case["relevant_document_ids"],
            "question_type": case["question_type"]
        })

    return experiment_results


def run_query_transformation():

    experiment_results = []

    for case in evaluation_dataset:

        question_id = case["question_id"]
        department = case["department"]

        # Retrieve saved rewritten query
        transformed_query = rewritten_queries[question_id]

        # Hybrid retrieval using rewritten query
        retrieved_results = hybrid_search(
            transformed_query,
            department=department,
            top_k=5
        )

        # Rerank retrieved chunks
        reranked_results = rerank_hybrid_results(
            transformed_query,
            retrieved_results
        )

        # Extract unique document IDs
        retrieved_document_ids = list({
            result["metadata"]["document_id"]
            for result in reranked_results[:5]
        })

        experiment_results.append({
            "question_id": question_id,
            "question": case["question"],
            "rewritten_query": transformed_query,
            "department": department,
            "retrieved_document_ids": retrieved_document_ids,
            "relevant_document_ids": case["relevant_document_ids"],
            "question_type": case["question_type"]
        })

    return experiment_results

def evaluate_retrieval(results):

    answerable_results = [
        result for result in results
        if result["question_type"] != "unanswerable"
    ]

    total_expected = 0
    total_relevant_retrieved = 0
    total_retrieved = 0

    for result in answerable_results:

        expected_ids = set(result["relevant_document_ids"])
        retrieved_ids = set(result["retrieved_document_ids"])

        relevant_retrieved = expected_ids.intersection(
            retrieved_ids
        )

        total_expected += len(expected_ids)
        total_relevant_retrieved += len(relevant_retrieved)
        total_retrieved += len(retrieved_ids)

    recall = (
        total_relevant_retrieved / total_expected
        if total_expected else 0
    )

    precision = (
        total_relevant_retrieved / total_retrieved
        if total_retrieved else 0
    )

    print("\nRetrieval Evaluation:")
    print("Answerable questions:", len(answerable_results))
    print("Expected relevant documents:", total_expected)
    print("Relevant documents retrieved:", total_relevant_retrieved)
    print("Total retrieved documents:", total_retrieved)

    print("Retrieval Recall:", round(recall * 100, 2), "%")
    print("Context Precision:", round(precision * 100, 2), "%")


def analyze_experiments():

    results_path = (
        Path(__file__).parent
        / "retrieval_experiment_results.json"
    )

    with open(results_path, "r", encoding="utf-8") as file:
        experiments = json.load(file)

    basic = {
        result["question_id"]: result
        for result in experiments["basic_vector_search"]
    }

    hybrid = {
        result["question_id"]: result
        for result in experiments["hybrid_search"]
    }

    reranked = {
        result["question_id"]: result
        for result in experiments["hybrid_reranking"]
    }

    transformed = {
        result["question_id"]: result
        for result in experiments["query_transformation"]
    }

    print("\nQUERY TRANSFORMATION IMPROVEMENTS")

    improved_questions = 0

    for question_id in basic:

        expected = set(
            basic[question_id]["relevant_document_ids"]
        )

        basic_found = expected.intersection(
            set(basic[question_id]["retrieved_document_ids"])
        )

        transformed_found = expected.intersection(
            set(transformed[question_id]["retrieved_document_ids"])
        )

        if len(transformed_found) > len(basic_found):

            improved_questions += 1

            print("\nQuestion ID:", question_id)
            print("Question:", basic[question_id]["question"])
            print("Basic vector search found:", sorted(basic_found))
            print("Transformed search found:", sorted(transformed_found))

    print("\nQuestions improved:", improved_questions)

    print("\nRERANKING ORDER CHANGES")

    changed_rankings = 0

    for question_id in hybrid:

        hybrid_ids = hybrid[question_id]["retrieved_document_ids"]
        reranked_ids = reranked[question_id]["retrieved_document_ids"]

        if hybrid_ids != reranked_ids:
            changed_rankings += 1

    print("Questions with changed document order:", changed_rankings)



if __name__ == "__main__":

    analyze_experiments()

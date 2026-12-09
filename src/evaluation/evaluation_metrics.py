
import json
from pathlib import Path

# Load previously saved evaluation results
RESULTS_PATH = (
    Path(__file__).parent / "evaluation_results.json"
)

with open(RESULTS_PATH, "r", encoding="utf-8") as file:
    evaluation_results = json.load(file)

print("Evaluation results loaded:", len(evaluation_results))


# Evaluate abstention behaviour
unanswerable_results = [
    result for result in evaluation_results
    if result["question_type"] == "unanswerable"
]

correct_abstentions = 0

for result in unanswerable_results:

    answer = result["answer"].lower()

    refused = (
        "don't have enough information" in answer
        or "do not have enough information" in answer
        or "cannot answer" in answer
        or "can't answer" in answer
    )

    if refused:
        correct_abstentions += 1

abstention_accuracy = (
    correct_abstentions / len(unanswerable_results)
    if unanswerable_results else 0
)

print("\nAbstention Evaluation:")
print("Unanswerable questions:", len(unanswerable_results))
print("Correct abstentions:", correct_abstentions)
print(
    "Abstention Accuracy:",
    round(abstention_accuracy * 100, 2),
    "%"
)


# Evaluate retrieval relevance

total_relevant = 0
total_retrieved_relevant = 0

for result in evaluation_results:

    expected_ids = set(result["relevant_document_ids"])
    retrieved_ids = set(result["retrieved_document_ids"])

    relevant_retrieved = expected_ids.intersection(
        retrieved_ids
    )

    total_relevant += len(expected_ids)
    total_retrieved_relevant += len(relevant_retrieved)

retrieval_recall = (
    total_retrieved_relevant / total_relevant
    if total_relevant else 0
)

print("\nRetrieval Relevance Evaluation:")
print("Expected relevant documents:", total_relevant)
print("Relevant documents retrieved:", total_retrieved_relevant)
print(
    "Retrieval Recall:",
    round(retrieval_recall * 100, 2),
    "%"
)


# Evaluate context precision

total_retrieved = 0
total_retrieved_relevant = 0

for result in evaluation_results:

    # Exclude unanswerable questions
    if result["question_type"] == "unanswerable":
        continue

    expected_ids = set(result["relevant_document_ids"])
    retrieved_ids = set(result["retrieved_document_ids"])

    relevant_retrieved = expected_ids.intersection(
        retrieved_ids
    )

    total_retrieved += len(retrieved_ids)
    total_retrieved_relevant += len(relevant_retrieved)

context_precision = (
    total_retrieved_relevant / total_retrieved
    if total_retrieved else 0
)

print("\nContext Precision Evaluation:")
print("Total retrieved documents:", total_retrieved)
print("Relevant retrieved documents:", total_retrieved_relevant)
print(
    "Context Precision:",
    round(context_precision * 100, 2),
    "%"
)


# Evaluate context recall

total_expected_documents = 0
total_found_documents = 0

for result in evaluation_results:

    if result["question_type"] == "unanswerable":
        continue

    expected_ids = set(result["relevant_document_ids"])
    retrieved_ids = set(result["retrieved_document_ids"])

    found_documents = expected_ids.intersection(
        retrieved_ids
    )

    total_expected_documents += len(expected_ids)
    total_found_documents += len(found_documents)

context_recall = (
    total_found_documents / total_expected_documents
    if total_expected_documents else 0
)

print("\nContext Recall Evaluation:")
print("Expected relevant documents:", total_expected_documents)
print("Relevant documents found:", total_found_documents)
print(
    "Context Recall:",
    round(context_recall * 100, 2),
    "%"
)

# Evaluate faithfulness using grounding verification

answerable_results = [
    result for result in evaluation_results
    if result["question_type"] != "unanswerable"
]

faithful_answers = sum(
    1 for result in answerable_results
    if result["grounding_result"] == "SUPPORTED"
)

faithfulness = (
    faithful_answers / len(answerable_results)
    if answerable_results else 0
)

print("\nFaithfulness Evaluation:")
print("Answerable questions:", len(answerable_results))
print("Grounded answers:", faithful_answers)
print(
    "Faithfulness:",
    round(faithfulness * 100, 2),
    "%"
)
print("\nUnsupported Answerable Responses:")

for result in answerable_results:
    if result["grounding_result"] != "SUPPORTED":
        print("\nQuestion ID:", result["question_id"])
        print("Question:", result["question"])
        print("Expected Answer:", result["expected_answer"])
        print("Generated Answer:", result["answer"])
        print("Retrieved Documents:", result["retrieved_document_ids"])

# Evaluate answer relevance using semantic similarity

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

answerable_results = [
    result for result in evaluation_results
    if result["question_type"] != "unanswerable"
]

model = SentenceTransformer("all-MiniLM-L6-v2")

expected_answers = [
    result["expected_answer"]
    for result in answerable_results
]

generated_answers = [
    result["answer"]
    for result in answerable_results
]

expected_embeddings = model.encode(expected_answers)
generated_embeddings = model.encode(generated_answers)

similarity_scores = cosine_similarity(
    expected_embeddings,
    generated_embeddings
)

answer_relevance = sum(
    similarity_scores[i][i]
    for i in range(len(answerable_results))
) / len(answerable_results)

print("\nAnswer Relevance Evaluation:")
print("Answerable questions:", len(answerable_results))
print(
    "Average Semantic Similarity:",
    round(answer_relevance * 100, 2),
    "%"
)

# Evaluate citation correctness

answerable_results = [
    result for result in evaluation_results
    if result["question_type"] != "unanswerable"
]

total_citations = 0
correct_citations = 0

for result in answerable_results:

    expected_ids = set(result["relevant_document_ids"])

    for citation in result["citations"]:
        total_citations += 1

        if citation["document_id"] in expected_ids:
            correct_citations += 1

citation_correctness = (
    correct_citations / total_citations
    if total_citations else 0
)

print("\nCitation Correctness Evaluation:")
print("Total citations:", total_citations)
print("Correct citations:", correct_citations)
print(
    "Citation Correctness:",
    round(citation_correctness * 100, 2),
    "%"
)
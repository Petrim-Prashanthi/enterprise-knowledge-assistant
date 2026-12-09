
import json
from pathlib import Path
from src.conversation_memory import ConversationMemory
from src.query_processor import process_query

# Load evaluation dataset
DATASET_PATH = (
    Path(__file__).parent / "evaluation_dataset.json"
)
RESULTS_PATH = (
    Path(__file__).parent / "evaluation_results.json"
)
with open(DATASET_PATH, "r", encoding="utf-8") as file:
    evaluation_dataset = json.load(file)

print("Evaluation dataset loaded successfully!")
print("Total evaluation questions:", len(evaluation_dataset))

# Display question distribution
question_types = {}

for question in evaluation_dataset:
    question_type = question["question_type"]

    question_types[question_type] = (
        question_types.get(question_type, 0) + 1
    )

print("\nQuestion Distribution:")

for question_type, count in question_types.items():
    print(question_type, ":", count)


# Prepare independent test cases
evaluation_cases = []

for question_data in evaluation_dataset:

    conversation_memory = ConversationMemory()

    # Restore conversation history for follow-up questions
    for message in question_data.get("conversation_history", []):
        conversation_memory.add_message(
            message["role"],
            message["content"]
        )

    evaluation_cases.append({
        "question_id": question_data["question_id"],
        "question": question_data["question"],
        "expected_answer": question_data["expected_answer"],
        "relevant_document_ids": question_data["relevant_document_ids"],
        "department": question_data["department"],
        "question_type": question_data["question_type"],
        "conversation_memory": conversation_memory
    })

print("\nEvaluation cases prepared:", len(evaluation_cases))

follow_up_cases = [
    case for case in evaluation_cases
    if case["question_type"] == "follow_up"
]

print("Follow-up cases:", len(follow_up_cases))

print(
    "First follow-up history:",
    follow_up_cases[0]["conversation_memory"].get_history()
)


# Run RAG pipeline for each evaluation case
evaluation_results = []
from datetime import datetime
import shutil

if RESULTS_PATH.exists():
    backup_path = RESULTS_PATH.with_name(
        f"evaluation_results_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    shutil.copy2(RESULTS_PATH, backup_path)
    print("Previous evaluation backed up to:", backup_path)

for case in evaluation_cases:

    print("\n" + "=" * 60)
    print("Evaluating:", case["question_id"])
    print("Question:", case["question"])
    print("Department:", case["department"])

    rewritten_query, retrieved_results, answer, citations, grounding_result = process_query(
        case["question"],
        department=case["department"],
        conversation_memory=case["conversation_memory"]
    )
    if case["question_id"] == "Q004":
       print("\nQ004 Retrieved Context:")

    for result in retrieved_results:
        print("\nDocument:", result["metadata"]["document_id"])
        print("Content:", result["content"])

    evaluation_results.append({
        "question_id": case["question_id"],
        "question": case["question"],
        "expected_answer": case["expected_answer"],
        "rewritten_query": rewritten_query,
        "retrieved_document_ids": [
            result["metadata"]["document_id"]
            for result in retrieved_results
        ],
        "answer": answer,
        "citations": citations,
        "grounding_result": grounding_result,
        "relevant_document_ids": case["relevant_document_ids"],
        "department": case["department"],
        "question_type": case["question_type"]
    })
    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(
            evaluation_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"Saved {len(evaluation_results)} "
        f"evaluation results."
    )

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
    "Abstention accuracy:",
    round(abstention_accuracy * 100, 2),
    "%"
)

print("\nEvaluation pipeline completed!")
print("Questions processed:", len(evaluation_results))

from src.llm_client import generate_rag_answer

q004_context = [
    {
        "content": (
            "Employees must complete security training and "
            "obtain department manager approval."
        )
    }
]

answer = generate_rag_answer(
    "What must employees complete before requesting production access?",
    q004_context
)

print("\nQ004 Answer Generation Test:")
print(answer)
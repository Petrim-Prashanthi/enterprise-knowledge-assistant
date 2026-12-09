from src.llm_client import verify_grounding

retrieved_chunks = [
    {
        "content": """
        Production Access Policy

        Employees must complete security training and
        obtain department manager approval.

        Requests must be submitted through the internal
        access portal.
        """
    }
]

answer = (
    "Employees must complete security training and "
    "obtain approval from their department manager "
    "before requesting production access."
)

result = verify_grounding(answer, retrieved_chunks)

print("Grounding Test Result:", result)
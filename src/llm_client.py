import os
from dotenv import load_dotenv
import time
from groq import Groq, RateLimitError

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

print("Groq client initialized successfully!")


def generate_response(prompt):

    for attempt in range(4):

        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return response.choices[0].message.content

        except RateLimitError:

            if attempt == 3:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f"Groq rate limit reached. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)


def rewrite_query(conversation_history, current_query):

    prompt = f"""
    You are a query rewriting assistant for an enterprise
    knowledge retrieval system.

    Conversation history:
    {conversation_history}

    Current user query:
    {current_query}

    Instructions:
    1. Rewrite the current query as a standalone question.
    2. Use conversation history to resolve missing context.
    3. Preserve the original intent.
    4. Do not answer the question.
    5. Return only the rewritten query.
    """

    rewritten_query = generate_response(prompt)

    return rewritten_query.strip()

def generate_rag_answer(query, retrieved_chunks):

    context = "\n\n".join(
        [chunk["content"] for chunk in retrieved_chunks]
    )

    prompt = f"""
    You are an enterprise knowledge assistant.

    Answer the user's question using ONLY the
    information provided in the context.

    Context:
    {context}

    Question:
    {query}

    Instructions:
    1. Identify the information in the context
       that directly answers the question.
    2. Use relevant statements from the context
       to construct your answer.
    3. You may combine multiple statements if
       together they answer the question.
    4. Do not use outside knowledge or invent facts.
    5. Only refuse when the context genuinely
       does not contain enough information.
    6. If the answer is unavailable, respond:
       "I don't have enough information to answer
       this question."
    7. Give a clear and concise answer.
    """

    answer = generate_response(prompt)

    return answer.strip()

def verify_grounding(answer, retrieved_chunks):

    context = "\n\n".join(
        [chunk["content"] for chunk in retrieved_chunks]
    )

    prompt = f"""
    You are an enterprise answer verification assistant.

    Your task is to determine whether the factual
    information in the answer is supported by the context.

    Context:
    {context}

    Answer:
    {answer}

    Instructions:
    1. Compare the meaning of each factual claim
       with the information in the context.
    2. Accept paraphrased statements when their
       meaning is supported by the context.
    3. Do not require the answer to use the exact
       wording of the context.
    4. Do not assume details that the context
       does not explicitly establish.
    5. If every factual claim is supported,
       return SUPPORTED.
    6. If any factual claim is unsupported,
       return NOT SUPPORTED.

    Return only SUPPORTED or NOT SUPPORTED.
    """

    result = generate_response(prompt)

    return result.strip().upper()

def generate_citations(retrieved_chunks):

    citations = []

    for chunk in retrieved_chunks:
        metadata = chunk["metadata"]

        citation = {
            "document_id": metadata["document_id"],
            "source": metadata["source"],
            "department": metadata["department"],
            "file_type": metadata.get("file_type", "Unknown"),
            "chunk_id": metadata.get("chunk_id","Unknown"),
            "supporting_content": chunk["content"]
        }

        if not any(
            existing["document_id"] == citation["document_id"]
            and existing["chunk_id"] == citation["chunk_id"]
            for existing in citations
        ):
            citations.append(citation)

    return citations

if __name__ == "__main__":

    retrieved_chunks = [
    {
        "content": """
        Production access requests must be approved
        by the department manager.
        The IT Administrator grants access
        after approval.
        """,
        "metadata": {
            "document_id": "IT001",
            "source": "it001.txt",
            "department": "IT"
        }
    }
]

    answer = generate_rag_answer(
    "Who approves production access requests?",
    retrieved_chunks
)

    print("\nGenerated Answer:", answer)

    answer = generate_response(
    "Explain what Retrieval Augmented Generation is in simple terms."
)

    print("\nLLM Response:")
    print(answer)

    history = """
    User: What is the production access policy?
    Assistant: Production access requests must be submitted
    through the internal access portal and approved by
    the department manager.
    """

    current_query = "Who approves it?"

    rewritten_query = rewrite_query(
        history,
        current_query
    )

    print("\nOriginal Query:", current_query)
    print("Rewritten Query:", rewritten_query)

    citations = generate_citations(retrieved_chunks)

    print("\nGenerated Citations:")

    for citation in citations:
        print(citation)

    print("\nGrounding Verification:")

    supported_answer = (
        "The department manager approves production access requests."
    )

    unsupported_answer = (
        "The IT Administrator approves production access requests."
    )

    print(
        "Supported answer:",
        verify_grounding(supported_answer, retrieved_chunks)
    )

    print(
        "Unsupported answer:",
        verify_grounding(unsupported_answer, retrieved_chunks)
    )

import re
import os


def clean_text(text):
    # Replace multiple spaces and tabs with a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around newline characters
    text = re.sub(r" *\n *", "\n", text)

    # Replace multiple consecutive newlines with a single newline
    text = re.sub(r"\n+", "\n", text)

    # Remove leading and trailing whitespace
    text = text.strip()

    return text

def extract_metadata(filepath):
    filename = os.path.basename(filepath)
    document_id = os.path.splitext(filename)[0].upper()

    if document_id.startswith("HR"):
        department = "HR"
    elif document_id.startswith("IT"):
        department = "IT"
    elif document_id.startswith("FIN"):
        department = "Finance"
    else:
        department = "Unknown"

    return {
        "document_id": document_id,
        "department": department
    }

def chunk_text(text, chunk_size=500, overlap=50):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end]
        chunks.append(chunk)

        start = end - overlap

    return chunks

def chunk_documents(documents):
    all_chunks = []

    for document in documents:
        chunks = chunk_text(document["content"])

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "content": chunk,
                "metadata": {
                    **document["metadata"],
                    "chunk_id": index
                }
            })

    return all_chunks

if __name__ == "__main__":
    sample_text = "A" * 1200

    chunks = chunk_text(sample_text)

    print("\nTotal chunks:", len(chunks))
    print("\nOverlap verified:", chunks[0][-50:] == chunks[1][:50])
    for index, chunk in enumerate(chunks):
        print(f"\nChunk {index + 1}:")
        print("Length:", len(chunk))
        print("First 10 characters:", chunk[:10])
       
    sample_text = """
        EMPLOYEE LEAVE POLICY


            Employees are eligible for 20 paid leave days annually.


    """

    cleaned = clean_text(sample_text)

    print("Before cleaning:")
    print(repr(sample_text))

    print("\nAfter cleaning:")
    print(repr(cleaned))

    print("\nMetadata extraction tests:")

    print(extract_metadata("data/raw/hr001.pdf"))
    print(extract_metadata("data/raw/it005.docx"))
    print(extract_metadata("data/raw/fin010.csv"))
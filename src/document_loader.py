import os
from pypdf import PdfReader
from docx import Document
import csv
from text_preprocessor import clean_text, extract_metadata, chunk_documents


def load_docx(filepath):

    doc = Document(filepath)

    content = ""

    for paragraph in doc.paragraphs:
        content += paragraph.text + "\n"

    return {
        "content": content,
        "metadata": {
            "source": os.path.basename(filepath),
            "file_type": "docx"
        }
    }

def load_csv(filepath):

    content = ""

    with open(filepath, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            content += (
                f"Document ID: {row['Document ID']}\n"
                f"Department: {row['Department']}\n"
                f"Title: {row['Title']}\n"
                f"Content: {row['Content']}\n"
            )

    return {
        "content": content,
        "metadata": {
            "source": os.path.basename(filepath),
            "file_type": "csv"
        }
    }

def load_txt(filepath):

    with open(filepath, "r", encoding="utf-8") as file:
        content = file.read()

    return {
        "content": content,
        "metadata": {
            "source": os.path.basename(filepath),
            "file_type": "txt"
        }
    }

def load_pdf(filepath):

    reader = PdfReader(filepath)

    content = ""

    for page in reader.pages:
        content += page.extract_text() or ""

    return {
        "content": content,
        "metadata": {
            "source": os.path.basename(filepath),
            "file_type": "pdf"
        }
    }

def load_document(filepath):
    extension = os.path.splitext(filepath)[1].lower()

    if extension == ".txt":
        return load_txt(filepath)
    elif extension == ".pdf":
        return load_pdf(filepath)
    elif extension == ".docx":
        return load_docx(filepath)
    elif extension == ".csv":
        return load_csv(filepath)
    else:
        raise ValueError(f"Unsupported file type: {extension}")

def load_all_documents(directory):
    documents = []

    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)

        if os.path.isfile(filepath):
            try:
                document = load_document(filepath)

                document["content"] = clean_text(document["content"])

                extra_metadata = extract_metadata(filepath)
                document["metadata"].update(extra_metadata)

                documents.append(document)
            except ValueError as error:
                print(error)

    return documents

if __name__ == "__main__":
    all_documents = load_all_documents("data/raw")

    all_chunks = chunk_documents(all_documents)

    print("\nTotal documents:", len(all_documents))
    print("Total chunks:", len(all_chunks))

    print("\nFirst chunk:")
    print("Content:", all_chunks[0]["content"])
    print("Metadata:", all_chunks[0]["metadata"])
    

    from collections import Counter

    departments = Counter(
        document["metadata"]["department"]
        for document in all_documents
    )

    print(departments)
    all_documents = load_all_documents("data/raw")

    print("\nTotal documents loaded:", len(all_documents))

    print("\nCleaned document content:")
    print(all_documents[0]["content"][:300])

    txt_document = load_txt("data/raw/hr001.txt")
    print("TXT:", txt_document["metadata"])
    print(txt_document["content"][:100])

    pdf_document = load_pdf("data/raw/hr001.pdf")
    print("\nPDF:", pdf_document["metadata"])
    print(pdf_document["content"][:100])

    docx_document = load_docx("data/raw/hr001.docx")
    print("\nDOCX:", docx_document["metadata"])
    print(docx_document["content"][:100])

    csv_document = load_csv("data/raw/hr001.csv")
    print("\nCSV:", csv_document["metadata"])
    print(csv_document["content"][:300])

    test_files = [
    "data/raw/hr001.txt",
    "data/raw/hr001.pdf",
    "data/raw/hr001.docx",
    "data/raw/hr001.csv"
    ]



import re
import json
from rank_bm25 import BM25Okapi
from nltk.stem import WordNetLemmatizer
lemmatizer = WordNetLemmatizer()

def tokenize(text):
    words = re.findall(r'\b\w+\b', text.lower())

    lemmatized_words = [
        "leave" if word == "leaves"
        else lemmatizer.lemmatize(word)
        for word in words
    ]

    return lemmatized_words

# Load existing document chunks
with open(
    "data/embeddings/embedded_chunks.json",
    "r",
    encoding="utf-8"
) as file:
    embedded_chunks = json.load(file)

# Tokenize document contents
tokenized_corpus = [
    tokenize(chunk["content"])
    for chunk in embedded_chunks
]

print("Total tokenized chunks:", len(tokenized_corpus))

# Create BM25 index
bm25 = BM25Okapi(tokenized_corpus)

print("BM25 index created successfully!")

def search_bm25(query, top_k=3):

    # Tokenize query
    tokenized_query = tokenize(query)
    

    # Calculate BM25 scores
    scores = bm25.get_scores(tokenized_query)

    # Get indices of top matching chunks
    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:
        result = embedded_chunks[index].copy()
        result["bm25_score"] = float(scores[index])
        results.append(result)

    return results

if __name__ == "__main__":

    query = "How many paid leaves can employees take?"

    results = search_bm25(query)

    print("\nBM25 Search Results:")

    for result in results:
        print("\nContent:", result["content"])
        print("Metadata:", result["metadata"])
        print("BM25 Score:", result["bm25_score"])

    print("\nQuery tokens:")
    print(tokenize(query))

    print("\nEmployee Leave Policy score:")

    for i, chunk in enumerate(embedded_chunks):
        if chunk["metadata"]["document_id"] == "HR001":
            print(
                chunk["metadata"]["source"],
                bm25.get_scores(tokenize(query))[i]
            )
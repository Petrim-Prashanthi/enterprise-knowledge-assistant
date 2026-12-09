
# Retrieval Experiment Report
## Enterprise Knowledge Assistant

### 1. Objective

The objective of this experiment was to evaluate different retrieval strategies and measure their impact on document retrieval performance.

Four retrieval configurations were compared using the same evaluation dataset of 30 questions across HR, IT, and Finance departments.

### 2. Experimental Setup

- Total evaluation questions: 30
- Answerable questions: 25
- Unanswerable questions: 5
- Departments: HR, IT, Finance
- Retrieval limit: Top 5 chunks
- Embedding model: all-MiniLM-L6-v2
- Vector database: FAISS
- Sparse retrieval: BM25
- Fusion technique: Reciprocal Rank Fusion (RRF)
- Reranking model: cross-encoder/ms-marco-MiniLM-L-6-v2

Department filtering was applied in every experiment.

### 3. Experiments

#### Experiment 1: Basic Vector Search

Used dense semantic retrieval with FAISS cosine similarity.

#### Experiment 2: Hybrid Search

Combined dense vector retrieval and BM25 keyword retrieval using Reciprocal Rank Fusion.

#### Experiment 3: Hybrid Search + Reranking

Applied a CrossEncoder to reorder the top-five hybrid retrieval results based on query-document relevance.

#### Experiment 4: Query Transformation + Hybrid Search + Reranking

Used previously generated rewritten queries, followed by hybrid retrieval and CrossEncoder reranking.

### 4. Results

| Metric | Vector | Hybrid | Hybrid + Reranking | Query Transformation + Hybrid + Reranking |
|---|---:|---:|---:|---:|
| Retrieval Recall | 88.00% | 92.00% | 92.00% | 100.00% |
| Context Precision | 43.14% | 33.33% | 33.33% | 39.68% |

### 5. Analysis

- Basic vector search achieved the highest context precision but missed three relevant document IDs.
- Hybrid search improved recall from 88% to 92%, but reduced precision.
- Reranking changed document ordering for four questions, although document-level recall and precision remained unchanged.
- Query transformation recovered relevant documents for three follow-up questions that basic vector search had missed.

### 6. Conclusion

The final configuration achieved 100% retrieval recall and 39.68% context precision.

Query transformation produced the strongest measurable improvement in retrieval coverage.

Although reranking changed the order of retrieved documents, its effectiveness requires rank-sensitive evaluation metrics to establish whether the new ordering is better.

The experiment demonstrates the value of combining semantic retrieval, keyword retrieval, ranking, and conversational query transformation in an enterprise knowledge assistant.

### 7. Evaluation Limitations

- Retrieval recall and context recall use the same document-ID overlap calculation in this evaluation.
- Context precision is document-level micro-averaged precision, not rank-sensitive context precision.
- Reranking was evaluated using document presence and ordering changes, not a ranking-quality metric such as MRR or nDCG.
- Query transformation was evaluated using saved rewritten queries from the existing RAG evaluation.

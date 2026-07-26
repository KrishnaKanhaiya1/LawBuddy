# ⚖️ LawBuddy — Legal Contract RAG System

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg?style=for-the-badge&logo=python)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple.svg?style=for-the-badge)](https://www.trychroma.com/)
[![Google Gemini API](https://img.shields.io/badge/Gemini_API-v1.5-orange.svg?style=for-the-badge&logo=google)](https://deepmind.google/technologies/gemini/)

> **A specialized legal document retrieval and question-answering system using Retrieval-Augmented Generation (RAG).** Indexes NDAs, employment contracts, and case memos using `all-MiniLM-L6-v2` 384-dimensional vector embeddings into ChromaDB for constrained context extraction via Gemini API.

---

## 💡 RAG Architecture

```mermaid
graph LR
    Doc[PDF/TXT Contracts] --> Chunk[Text Chunking & Normalization]
    Chunk --> Embed[SentenceTransformer Embeddings]
    Embed --> VectorDB[(Chroma Vector DB)]
    Query[User Legal Question] --> VectorDB
    VectorDB --> Context[Top-K Legal Clauses]
    Context --> Gemini[Gemini API Constrained Generation]
    Gemini --> Answer[Verified Legal Answer with Citations]
```

---

## 🧮 Vector Cosine Similarity Metric

$$\cos(\theta) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\| \|\mathbf{B}\|} = \frac{\sum_{i=1}^{384} A_i B_i}{\sqrt{\sum_{i=1}^{384} A_i^2} \sqrt{\sum_{i=1}^{384} B_i^2}}$$

---

## 🛠️ Setup

```bash
git clone https://github.com/KrishnaKanhaiya1/LawBuddy.git
cd LawBuddy
pip install -r requirements.txt
python server.py
```

# LawBuddy — Legal Contract RAG & Retrieval Engine

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=for-the-badge&logo=python)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple.svg?style=for-the-badge)](https://www.trychroma.com/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-v1.5_Pro-4285F4.svg?style=for-the-badge&logo=google)](https://deepmind.google/technologies/gemini/)
[![Sentence Transformers](https://img.shields.io/badge/Embeddings-all--MiniLM--L6--v2-blue.svg?style=for-the-badge)](https://huggingface.co/sentence-transformers)

A domain-specific legal document question-answering platform built on a **Retrieval-Augmented Generation (RAG)** pipeline. **LawBuddy** indexes NDAs, employment agreements, case memos, and corporate bylaws into ChromaDB vector stores, enabling natural language legal contract queries backed by exact source citations.

---

## 📌 Executive Overview

Reviewing lengthy legal contracts to verify non-compete durations, liability caps, and confidentiality obligations is time-consuming. **LawBuddy** indexes legal documents into dense vector spaces, retrieving relevant contract clauses and passing constrained context to the Gemini API for precise, hallucination-free answers.

---

## 🏗️ RAG Pipeline Architecture

```mermaid
flowchart LR
    Docs[Legal PDF/TXT Files] --> Ingestion[Document Ingestion & Chunking]
    Ingestion --> Embeddings[SentenceTransformers Embedding Engine]
    Embeddings --> VectorDB[(ChromaDB Vector Store)]
    
    UserQuery[Legal Question] --> VectorDB
    VectorDB --> TopK[Top-K Relevant Contract Excerpts]
    TopK --> Gemini[Gemini API Constrained Generation]
    Gemini --> FinalAnswer[Answer with Source Citations]
```

---

## ✨ Key Feature Modules

* **Document Drag-and-Drop Ingestion**: Parses and processes PDF and TXT contract files.
* **Vector Similarity Search**: Converts queries into 384-dimensional embeddings using `all-MiniLM-L6-v2` for semantic clause matching.
* **Source Citation Cards**: Highlights the exact page numbers and document excerpts used to generate each answer.

---

## 🚀 Getting Started

### Prerequisites
* **Python**: `v3.10` or higher

### Environment Setup
Create a `.env` file:

```env
GEMINI_API_KEY=your_google_gemini_api_key
PORT=8000
```

### Installation
```bash
git clone https://github.com/KrishnaKanhaiya1/LawBuddy.git
cd LawBuddy

pip install -r requirements.txt
python server.py
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

# ⚖️ LawBuddy — Legal Contract RAG & Retrieval System

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=for-the-badge&logo=python)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple.svg?style=for-the-badge)](https://www.trychroma.com/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-v1.5_Pro-4285F4.svg?style=for-the-badge&logo=google)](https://deepmind.google/technologies/gemini/)
[![Sentence Transformers](https://img.shields.io/badge/Embeddings-all--MiniLM--L6--v2-blue.svg?style=for-the-badge)](https://huggingface.co/sentence-transformers)

A legal document retrieval and question-answering system built on a **Retrieval-Augmented Generation (RAG)** pipeline. **LawBuddy** indexes NDAs, employment agreements, case memos, and corporate bylaws into ChromaDB vector stores, enabling natural language legal contract queries backed by source citations.

---

## 📌 Executive Summary

Reviewing legal contracts to verify non-compete durations, liability caps, and confidentiality obligations can be time-consuming. **LawBuddy** indexes legal documents into dense vector spaces, retrieving relevant contract clauses and passing context to the Gemini API for answers backed by source citations.

---

## 🏗️ RAG Pipeline Architecture

```mermaid
flowchart LR
    Docs[Legal PDF/TXT Files] --> Ingestion[Document Ingestion & Chunking]
    Ingestion --> Embeddings[SentenceTransformers Embedding Engine]
    Embeddings --> VectorDB[(ChromaDB Vector Store)]
    
    UserQuery[Legal Question] --> VectorDB
    VectorDB --> TopK[Top-K Relevant Contract Excerpts]
    TopK --> Gemini[Gemini API Generation]
    Gemini --> FinalAnswer[Answer with Source Citations]
```

---

## ✨ Key Features

* **Document Ingestion**: Parses and processes PDF and TXT contract files.
* **Vector Similarity Search**: Converts queries into 384-dimensional embeddings using `all-MiniLM-L6-v2` for semantic clause matching.
* **Source Citation Cards**: Highlights page numbers and document excerpts used to generate each answer.
* **Legal Context Viewer**: Displays source clause context alongside generated answers.

---

## 💻 Tech Stack

* **Language**: Python 3.10+
* **Vector Database**: ChromaDB
* **Embeddings Model**: `sentence-transformers/all-MiniLM-L6-v2`
* **LLM Engine**: Google Gemini API
* **Backend**: Flask / FastAPI

---

## 🚀 Getting Started

### Prerequisites
* **Python**: `v3.10` or higher

### Environment Setup
Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_google_gemini_api_key
PORT=8000
```

### Installation & Run Commands
```bash
# Clone repository
git clone https://github.com/KrishnaKanhaiya1/LawBuddy.git
cd LawBuddy

# Install dependencies
pip install -r requirements.txt

# Start backend server
python server.py
```

---

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

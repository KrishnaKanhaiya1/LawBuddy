# LawBuddy — Legal Contract RAG System

[![CI Build](https://github.com/KrishnaKanhaiya1/LawBuddy/actions/workflows/ci.yml/badge.svg)](https://github.com/KrishnaKanhaiya1/LawBuddy/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-Chroma-purple.svg)](https://www.trychroma.com/)
[![Google Gemini API](https://img.shields.io/badge/Gemini_API-v1.5-orange.svg)](https://deepmind.google/technologies/gemini/)

A specialized legal document retrieval and question-answering system using Retrieval-Augmented Generation (RAG). Indexes NDAs, employment contracts, and case memos using `all-MiniLM-L6-v2` embeddings into ChromaDB for constrained context extraction via Gemini API.

---

## ⚙️ RAG Architecture

```mermaid
graph LR
    Doc[PDF/TXT Contracts] --> Chunk[Text Chunking & Normalization]
    Chunk --> Embed[SentenceTransformer Embeddings]
    Embed --> VectorDB[(Chroma Vector DB)]
    Query[User Legal Question] --> VectorDB
    VectorDB --> Context[Top-K Legal Snippets]
    Context --> Gemini[Gemini API Constrained Generation]
    Gemini --> Answer[Verified Legal Answer]
```

---

## 🛠️ Setup

```bash
git clone https://github.com/KrishnaKanhaiya1/LawBuddy.git
cd LawBuddy
cp .env.example .env
pip install -r requirements.txt
python server.py
```

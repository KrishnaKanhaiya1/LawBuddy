# ⚖️ LawBuddy — Legal Contract RAG & Context Retrieval System

[![Python](https://img.shields.io/badge/Python-v3.10+-blue.svg?style=for-the-badge&logo=python)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple.svg?style=for-the-badge)](https://www.trychroma.com/)
[![Google Gemini API](https://img.shields.io/badge/Gemini_API-v1.5-orange.svg?style=for-the-badge&logo=google)](https://deepmind.google/technologies/gemini/)

> **A specialized legal document retrieval and question-answering system using Retrieval-Augmented Generation (RAG).** Indexes NDAs, employment contracts, and case memos using `all-MiniLM-L6-v2` embeddings into ChromaDB for constrained context extraction via Gemini API.

---

## 💡 RAG Architecture

```mermaid
graph LR
    Doc[PDF/TXT Legal Contracts] --> Chunk[Text Chunking & Normalization]
    Chunk --> Embed[SentenceTransformer Vector Embeddings]
    Embed --> VectorDB[(Chroma Vector Database)]
    Query[User Legal Question] --> VectorDB
    VectorDB --> Context[Top-K Relevant Legal Clauses]
    Context --> Gemini[Gemini API Constrained Generation]
    Gemini --> Answer[Verified Legal Answer with Citations]
```

---

## ✨ UI Features & Functionality Inventory

| UI Feature Module | Interactive Functionality | Real User Flow |
| :--- | :--- | :--- |
| **Legal Contract Ingestion** | Drag-and-drop parser for PDF/TXT contracts, NDAs, and corporate bylaws. | Upload contract PDF $\rightarrow$ System chunks and vector-indexes file $\rightarrow$ Shows indexing status. |
| **Natural Language Legal QA** | Conversational search bar to query contract clauses in plain English. | Type "What is the non-compete clause duration?" $\rightarrow$ Click Search $\rightarrow$ View AI answer. |
| **Citation Context Viewer** | Displays exact clause excerpts and source document page numbers backing the AI answer. | Expand "Source Citations" accordion $\rightarrow$ Inspect exact contract text snippet used by LLM. |

---

## 🛠️ Local Developer Setup

```bash
git clone https://github.com/KrishnaKanhaiya1/LawBuddy.git
cd LawBuddy
pip install -r requirements.txt
python server.py
```

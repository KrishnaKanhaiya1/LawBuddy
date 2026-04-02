# LawBuddy – AI Knowledge Indexing System

A document retrieval system built for law firms to upload case documents (PDFs, text files, CSVs, spreadsheets) and ask natural-language questions against them. Answers are generated from the uploaded documents only, with full transparency into how each answer was produced.

## Quick Start

```bash
# 1. Clone and install
git clone <repo-url>
cd LawBuddy
pip install -r requirements.txt

# 2. Set your Gemini API key
cp .env.example .env
# Edit .env and add your key

# 3. Run
uvicorn server:app --reload --port 8000
```

Open http://localhost:8000 in your browser.

## How It Works

**Upload → Extract → Chunk → Embed → Index → Retrieve → Generate**

1. **Document Upload** – accepts PDF, TXT, CSV, XLSX files
2. **Text Extraction** – uses PyMuPDF for PDFs, pandas for tabular data
3. **Chunking** – recursive paragraph-aware splitter with configurable overlap
4. **Embedding** – sentence-transformers (`all-MiniLM-L6-v2`, 384-dim vectors)
5. **Indexing** – stored in ChromaDB with source metadata
6. **Retrieval** – cosine similarity search returns top-k chunks
7. **Generation** – Gemini assembles context and generates a grounded answer

Every step is logged and visible in the UI under "System Transparency."

## Project Structure

```
├── server.py          # FastAPI endpoints
├── ingestion.py       # Document text extraction
├── chunker.py         # Recursive text chunking
├── indexer.py         # Vector embedding + ChromaDB storage
├── retriever.py       # Similarity search
├── generator.py       # Gemini answer generation
├── config.py          # All tunable parameters
├── static/            # Frontend (HTML, CSS, JS)
├── sample_docs/       # Sample legal documents for testing
├── requirements.txt
├── Dockerfile
└── WRITEUP.md         # System design write-up
```

## Deployment

### Docker
```bash
docker build -t lawbuddy .
docker run -p 8000:8000 -e GEMINI_API_KEY=your_key lawbuddy
```

### Render.com
1. Push to GitHub
2. Connect repo on Render
3. Set `GEMINI_API_KEY` in environment variables
4. Deploy

## Configuration

All parameters in `config.py`:
- `CHUNK_SIZE` – target chunk size in characters (default: 500)
- `CHUNK_OVERLAP` – overlap between consecutive chunks (default: 50)
- `TOP_K` – number of chunks to retrieve per query (default: 5)
- `EMBEDDING_MODEL` – sentence-transformers model name
- `GEMINI_MODEL` – Gemini model variant

## Sample Documents

Five legal documents are included in `sample_docs/` for testing:
- Residential lease agreement
- Employment contract
- Mutual NDA
- Legal memo (case analysis)
- Corporate bylaws

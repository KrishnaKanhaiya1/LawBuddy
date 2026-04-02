# System Design Write-Up

## Approach

LawBuddy is a RAG (Retrieval-Augmented Generation) system designed for legal document retrieval. The core idea is straightforward: take uploaded documents, break them into searchable chunks, and when a user asks a question, find the most relevant chunks and use an LLM to synthesize an answer grounded in those specific excerpts.

I chose to build each pipeline component from scratch rather than wrapping a framework like LangChain, because the goal here is to demonstrate understanding of each stage—not just string together library calls.

## Architecture

**[View Interactive System Design Diagram on Whimsical](https://whimsical.com/lawbuddy-rag-system-architecture-RCUQ68gC1iMxpghnhq7M54)**

The system follows a linear pipeline:

```
Upload → Extract (Text/OCR) → Chunk → Embed → Store → [Query] → Retrieve → Generate → Display
```

Each stage produces structured logs that are surfaced in the UI, so the evaluator can inspect exactly what happened at every step.

## Key Decisions

**Hybrid Extraction (Smart Fallback OCR).** Real-world legal documents often include scanned contracts, image-based PDFs, or handwritten notes which lack a selectable text layer. Simply relying on PyPDF or PyMuPDF's `get_text()` is an incomplete architecture. I implemented a smart fallback:
1. Try to extract the digital text layer using PyMuPDF.
2. If the text is empty or unusually short (<50 chars), the system rasterizes the page into an image.
3. It sends the image to `gemini-2.5-flash` natively to perform state-of-the-art Optical Character Recognition (OCR). This achieves much higher accuracy than typical free tools like Tesseract, natively handles complex tables, and requires absolutely zero messy system dependency installations (like poppler or tesseract binaries) which is a massive deployment advantage.

**Chunking strategy.** I use a recursive paragraph-aware splitter. It first splits on double newlines (paragraph boundaries), then falls back to sentence splitting for oversized blocks. Each chunk gets a configurable overlap (default 50 chars) to preserve context across boundaries. This matters because naively splitting on character count mid-sentence destroys retrieval quality.

**Embedding model.** I chose `all-MiniLM-L6-v2` from sentence-transformers. It's a 384-dimensional model that balances quality and speed well. It runs locally (no API calls for embedding), which keeps latency low and avoids per-query costs. For a production system at scale I'd consider a larger model, but for this scope it works well.

**Vector store.** ChromaDB with persistent storage. It handles HNSW indexing internally, supports cosine similarity out of the box, and stores metadata alongside vectors. I use cosine distance for retrieval since it normalizes for document length, which matters when chunks vary in size.

**LLM.** Google Gemini (gemini-2.5-flash) for both the OCR pipeline and the Answer generation. The answer prompt explicitly instructs the model to answer only from the provided excerpts and cite source documents. This grounding constraint is important—without it the model happily hallucinates legal facts.

**No LangChain.** Every component (chunking, embedding, retrieval, prompting) is implemented directly. This makes the system easier to debug, easier to explain, and honestly easier to modify when something isn't working right.

## How Retrieval Works

1. The user's question is encoded into a 384-dim vector using the same embedding model used for indexing
2. ChromaDB performs approximate nearest neighbor search (HNSW) against all stored chunk vectors
3. Top-k results are returned with cosine similarity scores
4. Retrieved chunks are assembled into a context block with source attribution
5. The context + question are sent to Gemini with grounding instructions
6. The answer, retrieved chunks, similarity scores, and the full prompt are all returned to the UI

## Challenges

- **Chunk boundary quality.** Early versions split mid-paragraph and retrieval scores suffered. The recursive splitter fixed this by respecting natural text boundaries.
- **Page attribution.** Mapping chunks back to their source page number is imperfect for text files (which have no page concept). I handle this by searching the original page texts for the chunk content, falling back to page 1.
- **Context window management.** With 5 retrieved chunks of ~500 chars each, the total context stays well under Gemini's limits. But for larger chunk sizes or more results, this would need token counting and truncation.

## What I'd Improve

- **Hybrid retrieval.** Combine vector search with BM25 keyword matching for better recall on queries with specific terms (case numbers, names, dollar amounts).
- **Cross-encoder re-ranking.** Use a cross-encoder model to re-rank the top-k results from the bi-encoder retrieval. This significantly improves precision.
- **Chunk deduplication.** Overlapping chunks can lead to near-duplicate results. A dedup step before context assembly would clean this up.
- **Multi-document summarization.** For questions that span many documents, a map-reduce approach would handle longer contexts better than concatenating chunks.
- **User feedback loop.** Let users rate answers to build a test set for measuring retrieval quality over time.

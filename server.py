import shutil
import time
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import UPLOAD_DIR, STATIC_DIR, TOP_K, GEMINI_API_KEY
from ingestion import DocumentProcessor
from chunker import TextChunker
from indexer import VectorIndexer
from retriever import Retriever
from generator import AnswerGenerator

app = FastAPI(title="LawBuddy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

processor = DocumentProcessor()
chunker = TextChunker()
indexer = VectorIndexer()
retriever = Retriever(indexer)

# Lazy-init generator so server starts even without API key
_generator = None

def get_generator():
    global _generator
    if _generator is None:
        if not GEMINI_API_KEY:
            raise HTTPException(500, "GEMINI_API_KEY is not configured. Set it in your .env file.")
        _generator = AnswerGenerator()
    return _generator


class QueryRequest(BaseModel):
    question: str
    top_k: int = TOP_K


@app.get("/")
async def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "gemini_configured": bool(GEMINI_API_KEY),
        "index_size": indexer.collection.count()
    }


@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix.lower()
    if ext not in DocumentProcessor.SUPPORTED:
        raise HTTPException(400, f"Unsupported file type: {ext}")

    pipeline = {"stages": []}
    t0 = time.time()

    filepath = UPLOAD_DIR / file.filename
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)
    pipeline["stages"].append({
        "stage": "File Upload",
        "detail": f"Saved {file.filename} ({filepath.stat().st_size} bytes)"
    })

    result = processor.extract(str(filepath))
    pipeline["stages"].append({"stage": "Text Extraction", "detail": result["log"]})

    chunks, chunk_log = chunker.chunk(result["text"], file.filename, result["pages"])
    pipeline["stages"].append({"stage": "Chunking", "detail": chunk_log})

    idx_log = indexer.index_chunks(chunks)
    pipeline["stages"].append({"stage": "Embedding & Indexing", "detail": idx_log})

    pipeline["total_duration_ms"] = round((time.time() - t0) * 1000)

    return {
        "status": "success",
        "filename": file.filename,
        "chunks_created": len(chunks),
        "pipeline_log": pipeline
    }


@app.post("/api/query")
async def query_documents(req: QueryRequest):
    if indexer.collection.count() == 0:
        raise HTTPException(400, "No documents indexed yet. Please upload some documents first.")

    pipeline = {"stages": []}
    t0 = time.time()

    chunks, ret_log = retriever.search(req.question, req.top_k)
    pipeline["stages"].append({"stage": "Vector Retrieval", "detail": ret_log})

    gen = get_generator()
    answer, gen_log = gen.generate(req.question, chunks)
    pipeline["stages"].append({"stage": "Answer Generation", "detail": gen_log})

    pipeline["total_duration_ms"] = round((time.time() - t0) * 1000)

    return {
        "answer": answer,
        "retrieved_chunks": chunks,
        "pipeline_log": pipeline
    }


@app.get("/api/documents")
async def list_documents():
    files = []
    for f in UPLOAD_DIR.iterdir():
        if f.is_file():
            files.append({"name": f.name, "size": f.stat().st_size, "type": f.suffix})
    return {"documents": files, "index_stats": indexer.get_stats()}


@app.delete("/api/documents")
async def clear_all():
    for f in UPLOAD_DIR.iterdir():
        if f.is_file():
            f.unlink()
    indexer.clear()
    return {"status": "cleared"}


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

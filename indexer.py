import time
import chromadb
from sentence_transformers import SentenceTransformer
from config import CHROMA_DIR, EMBEDDING_MODEL


class VectorIndexer:
    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

    def index_chunks(self, chunks):
        start = time.time()

        texts = [c["text"] for c in chunks]
        embeddings = self.model.encode(texts, show_progress_bar=False).tolist()

        ids = [f"{c['source']}_chunk{c['chunk_index']}" for c in chunks]
        metadatas = [
            {
                "source": c["source"],
                "page": c["page"],
                "chunk_index": c["chunk_index"],
                "char_start": c["char_start"],
                "char_end": c["char_end"],
                "preview": c["text"][:200]
            }
            for c in chunks
        ]

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

        duration = round((time.time() - start) * 1000)
        return {
            "chunks_indexed": len(chunks),
            "embedding_dim": self.model.get_sentence_embedding_dimension(),
            "model": EMBEDDING_MODEL,
            "total_in_store": self.collection.count(),
            "duration_ms": duration
        }

    def get_stats(self):
        return {
            "total_chunks": self.collection.count(),
            "embedding_model": EMBEDDING_MODEL,
            "embedding_dim": self.model.get_sentence_embedding_dimension()
        }

    def clear(self):
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

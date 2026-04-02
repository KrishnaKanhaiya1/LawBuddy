import time


class Retriever:
    def __init__(self, indexer):
        self.indexer = indexer

    def search(self, query, top_k=5):
        start = time.time()

        query_vec = self.indexer.model.encode([query]).tolist()
        n = min(top_k, self.indexer.collection.count())
        if n == 0:
            return [], {"query": query, "results_found": 0, "duration_ms": 0}

        results = self.indexer.collection.query(
            query_embeddings=query_vec,
            n_results=n,
            include=["documents", "metadatas", "distances"]
        )

        chunks = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                dist = results["distances"][0][i]
                score = 1 - dist  # cosine distance -> similarity
                meta = results["metadatas"][0][i]
                chunks.append({
                    "text": doc,
                    "score": round(score, 4),
                    "source": meta["source"],
                    "page": meta["page"],
                    "chunk_index": meta["chunk_index"]
                })

        duration = round((time.time() - start) * 1000)
        log = {
            "query": query,
            "results_found": len(chunks),
            "top_score": chunks[0]["score"] if chunks else 0,
            "sources_hit": list(set(c["source"] for c in chunks)),
            "duration_ms": duration
        }
        return chunks, log

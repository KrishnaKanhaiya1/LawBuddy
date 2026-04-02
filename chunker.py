import re
import time


class TextChunker:
    """Recursive paragraph-aware chunker with configurable overlap."""

    def __init__(self, chunk_size=500, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text, source_file, pages=None):
        start = time.time()
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        chunks = []
        current = ""
        char_pos = 0

        for para in paragraphs:
            if len(current) + len(para) + 2 <= self.chunk_size:
                current = (current + "\n\n" + para).strip()
            else:
                if current:
                    chunks.append(self._make_chunk(current, source_file, pages, len(chunks), char_pos))
                    char_pos += len(current) - self.overlap

                if len(para) > self.chunk_size:
                    sub = self._split_long(para, source_file, pages, len(chunks), char_pos)
                    chunks.extend(sub)
                    if sub:
                        char_pos = sub[-1]["char_end"] - self.overlap
                    current = ""
                else:
                    tail = current[-self.overlap:] if current else ""
                    current = (tail + " " + para).strip()

        if current:
            chunks.append(self._make_chunk(current, source_file, pages, len(chunks), char_pos))

        duration = round((time.time() - start) * 1000)
        log = {
            "total_chunks": len(chunks),
            "chunk_size_setting": self.chunk_size,
            "overlap_setting": self.overlap,
            "avg_chunk_len": round(sum(len(c["text"]) for c in chunks) / max(len(chunks), 1)),
            "duration_ms": duration
        }
        return chunks, log

    def _make_chunk(self, text, source, pages, idx, char_pos):
        return {
            "text": text,
            "source": source,
            "page": self._locate_page(text, pages),
            "chunk_index": idx,
            "char_start": char_pos,
            "char_end": char_pos + len(text)
        }

    def _split_long(self, text, source, pages, start_idx, char_pos):
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current = ""

        for sent in sentences:
            if len(current) + len(sent) + 1 <= self.chunk_size:
                current = (current + " " + sent).strip()
            else:
                if current:
                    chunks.append(self._make_chunk(current, source, pages, start_idx + len(chunks), char_pos))
                    char_pos += len(current) - self.overlap
                tail = current[-self.overlap:] if current else ""
                current = (tail + " " + sent).strip()

        if current:
            chunks.append(self._make_chunk(current, source, pages, start_idx + len(chunks), char_pos))
        return chunks

    def _locate_page(self, chunk_text, pages):
        if not pages:
            return 1
        snippet = chunk_text[:80]
        for p in pages:
            if snippet in p["text"]:
                return p["page"]
        return 1

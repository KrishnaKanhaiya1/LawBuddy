import time
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL


class AnswerGenerator:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)

    def generate(self, query, chunks):
        start = time.time()

        context = self._assemble_context(chunks)
        prompt = self._build_prompt(query, context)

        try:
            response = self.model.generate_content(prompt)
            answer = response.text
        except Exception as e:
            answer = f"Error generating answer: {str(e)}. Please check your GEMINI_API_KEY and try again."

        duration = round((time.time() - start) * 1000)
        log = {
            "model": GEMINI_MODEL,
            "prompt_length": len(prompt),
            "context_chunks_used": len(chunks),
            "answer_length": len(answer),
            "duration_ms": duration,
            "full_prompt": prompt
        }
        return answer, log

    def _assemble_context(self, chunks):
        sections = []
        for i, c in enumerate(chunks):
            header = f"[Excerpt {i+1} | Source: {c['source']}, Page {c['page']} | Relevance: {c['score']}]"
            sections.append(f"{header}\n{c['text']}")
        return "\n\n---\n\n".join(sections)

    def _build_prompt(self, query, context):
        return (
            "You are a legal research assistant. Answer the user's question using ONLY "
            "the provided document excerpts below. Do not use outside knowledge.\n\n"
            "Rules:\n"
            "- Cite the source document name and page number for every factual claim using [Source: filename, Page N] format.\n"
            "- If the excerpts don't contain enough information, state that clearly.\n"
            "- Be precise and direct.\n"
            "- Format your answer using markdown: use **bold** for key terms, bullet points for lists, and headers for sections if the answer is long.\n"
            "- Start with a direct answer, then provide supporting details.\n\n"
            f"--- DOCUMENT EXCERPTS ---\n\n{context}\n\n"
            f"--- QUESTION ---\n{query}\n\n"
            "--- ANSWER ---\n"
        )

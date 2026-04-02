import time
from pathlib import Path
import fitz
import pandas as pd
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL


class DocumentProcessor:
    SUPPORTED = {'.pdf', '.txt', '.csv', '.xlsx', '.xls'}

    def extract(self, filepath):
        ext = Path(filepath).suffix.lower()
        log = {"file": Path(filepath).name, "steps": []}
        start = time.time()

        if ext == '.pdf':
            text, pages, ocr_count = self._pdf(filepath)
            log["steps"].append(f"Extracted {len(pages)} pages from PDF")
            if ocr_count > 0:
                log["steps"].append(f"Smart Fallback: Used Gemini Vision OCR on {ocr_count} scanned pages")
        elif ext == '.txt':
            text = Path(filepath).read_text(encoding='utf-8', errors='ignore')
            pages = [{"page": 1, "text": text}]
            log["steps"].append("Read plain text file")
        elif ext == '.csv':
            text, pages = self._csv(filepath)
            log["steps"].append("Parsed CSV into text")
        elif ext in {'.xlsx', '.xls'}:
            text, pages = self._excel(filepath)
            log["steps"].append("Parsed Excel spreadsheet")
        else:
            raise ValueError(f"Unsupported: {ext}")

        log["steps"].append(f"Extracted {len(text)} characters total")
        log["duration_ms"] = round((time.time() - start) * 1000)
        return {"text": text, "pages": pages, "log": log}

    def _pdf(self, filepath):
        doc = fitz.open(filepath)
        pages = []
        full = []
        ocr_pages_count = 0
        
        # Configure Gemini specifically for the OCR fallback
        if GEMINI_API_KEY:
            genai.configure(api_key=GEMINI_API_KEY)
            # Use gemini-2.5-flash for speed and vision capability
            ocr_model = genai.GenerativeModel(GEMINI_MODEL)
        else:
            ocr_model = None

        for i, page in enumerate(doc):
            t = page.get_text().strip()
            
            # SMART FALLBACK: If very little text, assume scanned layout/image
            if len(t) < 50 and ocr_model:
                pix = page.get_pixmap(dpi=150) # Moderate DPI for speed/quality balance
                img_bytes = pix.tobytes("png")
                
                prompt = (
                    "You are a highly accurate Optical Character Recognition (OCR) system. "
                    "Extract all text from this scanned document page exactly as written. "
                    "Maintain the structure as much as possible. Do NOT add any conversational text or markdown formatting. "
                    "Just return the raw text."
                )
                
                try:
                    response = ocr_model.generate_content([
                        prompt, 
                        {"mime_type": "image/png", "data": img_bytes}
                    ])
                    t = response.text.strip()
                    ocr_pages_count += 1
                except Exception as e:
                    # Fallback to whatever minimal text was found if OCR API fails
                    print(f"OCR failed for page {i+1}: {e}")
            
            pages.append({"page": i + 1, "text": t})
            full.append(t)
            
        doc.close()
        return "\n\n".join(full), pages, ocr_pages_count

    def _csv(self, filepath):
        df = pd.read_csv(filepath)
        text = df.to_string(index=False)
        return text, [{"page": 1, "text": text}]

    def _excel(self, filepath):
        df = pd.read_excel(filepath)
        text = df.to_string(index=False)
        return text, [{"page": 1, "text": text}]

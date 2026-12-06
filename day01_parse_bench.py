import time
import requests
from pypdf import PdfReader
import pymupdf4llm

# --- CONFIGURATION ---
PDF_PATH = "1706.03762v7.pdf"
OLLAMA_MODEL = "qwen2.5:7b"
OLLAMA_URL = "http://localhost:11434/api/chat"
USE_DOCLING = False  # Use PyMuPDF4LLM for layout-aware PDF extraction


# 1. NAIVE PARSER (pypdf)
def parse_naive(pdf_path: str) -> tuple[str, float]:
    start = time.perf_counter()
    reader = PdfReader(pdf_path)
    text = "\n\n".join([page.extract_text() or "" for page in reader.pages])
    elapsed = time.perf_counter() - start

    with open("naive_out.txt", "w", encoding="utf-8") as f:
        f.write(text)
    return text, elapsed


# 2. LAYOUT-AWARE PARSER (PyMuPDF4LLM or Docling)
def parse_layout_aware(pdf_path: str, use_docling: bool = False) -> tuple[str, float]:
    start = time.perf_counter()
    if not use_docling:
        md_text = pymupdf4llm.to_markdown(pdf_path)
    else:
        from docling.document_converter import DocumentConverter
        converter = DocumentConverter()
        result = converter.convert(pdf_path)
        md_text = result.document.export_to_markdown()
    elapsed = time.perf_counter() - start

    with open("layout_out.md", "w", encoding="utf-8") as f:
        f.write(md_text)
    return md_text, elapsed


# 3. ASK THE LOCAL OLLAMA CHAT MODEL
def ask_ollama(context: str, question: str) -> str:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a strict data extraction evaluator. Answer using ONLY the "
                        "provided context. If the answer cannot be reliably found or table "
                        "columns are too scrambled to identify, reply 'INSUFFICIENT DATA'. "
                        "Do not guess or use outside knowledge."
                    ),
                },
                {
                    "role": "user",
                    "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}\nANSWER:",
                },
            ],
            "options": {"temperature": 0},
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


if __name__ == "__main__":
    print(f"--- Benchmarking {PDF_PATH} with local Ollama model {OLLAMA_MODEL} ---\n")

    # Run both extractors
    naive_text, naive_time = parse_naive(PDF_PATH)
    print(f"[Naive - pypdf]        Time: {naive_time:.2f}s | Chars: {len(naive_text):,}")

    parser_label = "Docling" if USE_DOCLING else "PyMuPDF4LLM"
    layout_text, layout_time = parse_layout_aware(PDF_PATH, USE_DOCLING)
    print(f"[Layout - {parser_label}] Time: {layout_time:.2f}s | Chars: {len(layout_text):,}\n")

    # Benchmark questions tailored to 'Attention Is All You Need' (1706.03762.pdf)
    questions = [
        "1. What is the exact formula for scaled dot-product attention, and why is it scaled by the square root of dk?",
        "2. How many encoder and decoder layers did the Transformer use, and what sub-layers does each encoder layer contain?",
        "3. In Table 2, what EN-DE BLEU score and training cost in FLOPs are reported for the Transformer (big) model?",
        "4. How does the Transformer decoder prevent a position from attending to future positions?",
        "5. What F1 scores did the Transformer achieve on English constituency parsing in the WSJ-only and semi-supervised settings?"
    ]

    # Note: Slicing [:24000] keeps the context within free-tier token limits while including Pages 1-8
    naive_slice = naive_text[:24000]
    layout_slice = layout_text[:24000]

    for q in questions:
        print(f"\n{q}")
        naive_ans = ask_ollama(naive_slice, q)
        print(f"  -> Naive (pypdf):   {naive_ans}")

        layout_ans = ask_ollama(layout_slice, q)
        print(f"  -> Layout ({parser_label}): {layout_ans}")

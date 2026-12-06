import re
import time
from pathlib import Path
import numpy as np
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import (
    CharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

# ---------------------------------------------------------------------------
# 1. Load Your Local Files
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
POLICY_PATH = BASE_DIR / "policy.md"
TRANSCRIPT_PATH = BASE_DIR / "Transcript.txt"

POLICY_TEXT = POLICY_PATH.read_text(encoding="utf-8")
TRANSCRIPT_TEXT = TRANSCRIPT_PATH.read_text(encoding="utf-8")

embed_model = SentenceTransformer("all-MiniLM-L6-v2")


# ---------------------------------------------------------------------------
# 2. The Three Splitters
# ---------------------------------------------------------------------------
def split_fixed(text: str, chunk_size: int = 400) -> list[str]:
    splitter = CharacterTextSplitter(
        separator="",
        chunk_size=chunk_size,
        chunk_overlap=0,
    )
    return splitter.split_text(text)


def split_recursive_structured(text: str, chunk_size: int = 400, overlap: int = 40) -> list[str]:
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
    )
    sections = header_splitter.split_text(text)

    recursive = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for sec in sections:
        header_prefix = " > ".join(sec.metadata.values())
        for piece in recursive.split_text(sec.page_content):
            chunks.append(f"[{header_prefix}] {piece}" if header_prefix else piece)
    return chunks


def split_semantic(
    text: str, percentile_threshold: int = 20, max_chunk_size: int = 500
) -> list[str]:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(sentences) <= 1:
        return sentences

    embs = embed_model.encode(sentences, normalize_embeddings=True)
    sims = [float(np.dot(embs[i], embs[i + 1])) for i in range(len(embs) - 1)]
    cutoff = float(np.percentile(sims, percentile_threshold))

    chunks, current = [], [sentences[0]]
    for i, sim in enumerate(sims):
        next_sent = sentences[i + 1]
        candidate_len = len(" ".join(current)) + len(next_sent) + 1
        if sim < cutoff or candidate_len > max_chunk_size:
            chunks.append(" ".join(current))
            current = [next_sent]
        else:
            current.append(next_sent)
    if current:
        chunks.append(" ".join(current))
    return chunks


# ---------------------------------------------------------------------------
# 3. Diagnostics & ChromaDB Retrieval Check
# ---------------------------------------------------------------------------
def count_broken_boundaries(chunks: list[str]) -> int:
    broken = 0
    for c in chunks:
        s = c.strip()
        bad_start = bool(s) and s[0].islower()
        bad_end = bool(s) and s[-1] not in ".!?:)]"
        if bad_start or bad_end:
            broken += 1
    return broken


def run_benchmark(doc_name: str, text: str, queries: list[str]):
    print(f"\n=== BENCHMARK: {doc_name} ({len(text)} chars) ===")
    strategies = {
        "Fixed": lambda t: split_fixed(t),
        "Recursive": lambda t: split_recursive_structured(t),
        "Semantic": lambda t: split_semantic(t),
    }

    client = chromadb.Client()

    for name, fn in strategies.items():
        t0 = time.perf_counter()
        chunks = fn(text)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        lengths = [len(c) for c in chunks]
        broken = count_broken_boundaries(chunks)

        col_name = f"{doc_name}_{name}_{int(time.time() * 1000)}"
        col = client.create_collection(name=col_name)
        chunk_embs = embed_model.encode(chunks, normalize_embeddings=True).tolist()
        col.add(
            ids=[f"c_{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=chunk_embs,
        )

        print(
            f"\n[{name}] {elapsed_ms:6.1f} ms | chunks: {len(chunks):3d} "
            f"| len(min/avg/max): {min(lengths)}/{int(np.mean(lengths))}/{max(lengths)} "
            f"| broken cuts: {broken}"
        )

        for q in queries:
            q_emb = embed_model.encode([q], normalize_embeddings=True).tolist()
            top_chunk = col.query(query_embeddings=q_emb, n_results=1)["documents"][0][0]
            preview = top_chunk.replace("\n", " ")[:180]
            print(f"  Q: {q}\n  -> {preview}...")


if __name__ == "__main__":
    # Replace these with 2 real questions from your policy.md and Transcript.py
    policy_queries = [
        "Refund Policy: Under what specific conditions can a customer receive a refund for an annual subscription, and what happens if they request a refund after that window expires?",
        "What is the complete timeline for how AcmeCloud handles Customer Data after an account is terminated or canceled?",
    ]
    transcript_queries = [
        "Why do modern renewable power grids require the same sub-millisecond control loops used in high-frequency trading?",
        " According to Elena Rostova, why is it harder to acquire large electrical step-down transformers than AI GPUs?",
    ]

    run_benchmark("policy_md", POLICY_TEXT, policy_queries)
    run_benchmark("transcript_py", TRANSCRIPT_TEXT, transcript_queries)
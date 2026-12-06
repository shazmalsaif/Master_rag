import time
from pathlib import Path
import numpy as np
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Load  policy.md
POLICY_PATH = Path(__file__).resolve().parent / "policy.md"
POLICY_TEXT = POLICY_PATH.read_text(encoding="utf-8")

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
MAX_EMBED_TOKENS = embed_model.max_seq_length  # 256 for all-MiniLM-L6-v2
tokenizer = embed_model.tokenizer

# 2. Ground-truth eval set
EVAL_QUERIES = [
    (
        "What conditions qualify a first-time annual subscriber for a full refund?",
        ["first-time", "annual", "cancel", "written refund request", "14 calendar days"],
    ),
    (
        "How long is Customer Data retained inactive after account termination?",
        ["30 calendar days", "inactive"],
    ),
    (
        "What happens to a monthly subscription after cancellation, and are its fees refundable?",
        ["monthly", "non-refundable", "free tier"],
    ),
    (
        "What are the per-minute API request limits for Starter, Pro, and Enterprise tiers?",
        [
            "Starter Tier",
            "60 requests per minute",
            "Pro Tier",
            "600 requests per minute",
            "Enterprise Tier",
            "5,000 requests per minute",
        ],
    ),
    (
        "What remedy is available if AcmeCloud misses its monthly uptime commitment?",
        ["99.9%", "service credits", "future invoices", "cannot be redeemed for cash"],
    ),
]


def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False, truncation=False))


def jaccard_overlap(a: str, b: str) -> float:
    sa, sb = set(a.lower().split()), set(b.lower().split())
    return len(sa & sb) / max(len(sa | sb), 1)


def has_duplicate_slot(top_chunks: list[str], threshold: float = 0.35) -> bool:
    for i in range(len(top_chunks)):
        for j in range(i + 1, len(top_chunks)):
            if jaccard_overlap(top_chunks[i], top_chunks[j]) > threshold:
                return True
    return False


def run_grid():
    print(f"Loaded {POLICY_PATH.name} ({len(POLICY_TEXT)} chars, {count_tokens(POLICY_TEXT)} tokens)")
    print(f"Embedder max_seq_length = {MAX_EMBED_TOKENS} tokens\n")
    print(
        f"{'Size':>5} | {'Ovlp':>4} | {'Chunks':>6} | {'Trunc>256':>9} "
        f"| {'Recall@3':>8} | {'DupTop3':>7} | {'AvgCtxTok':>9}"
    )
    print("-" * 68)

    client = chromadb.Client()

    for size in [80, 180, 450]:
        for ovlp_ratio in [0.0, 0.15, 0.50]:
            overlap = int(size * ovlp_ratio)
            splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
                tokenizer,
                chunk_size=size,
                chunk_overlap=overlap,
                keep_separator="end",
            )
            chunks = splitter.split_text(POLICY_TEXT)
            trunc_count = sum(1 for c in chunks if count_tokens(c) > MAX_EMBED_TOKENS)

            col = client.create_collection(name=f"g_{size}_{overlap}_{int(time.time()*1000)}")
            embs = embed_model.encode(chunks, normalize_embeddings=True).tolist()
            col.add(ids=[f"c_{i}" for i in range(len(chunks))], documents=chunks, embeddings=embs)

            hits, dup_hits, ctx_tokens = 0, 0, []
            for q, must_contain in EVAL_QUERIES:
                q_emb = embed_model.encode([q], normalize_embeddings=True).tolist()
                top3 = col.query(query_embeddings=q_emb, n_results=min(3, len(chunks)))["documents"][0]
                combined = " ".join(top3).lower()
                if all(term.lower() in combined for term in must_contain):
                    hits += 1
                if has_duplicate_slot(top3):
                    dup_hits += 1
                ctx_tokens.append(sum(count_tokens(c) for c in top3))

            print(
                f"{size:5d} | {int(ovlp_ratio*100):3d}% | {len(chunks):6d} | {trunc_count:9d} "
                f"| {hits}/{len(EVAL_QUERIES):<6d} | {dup_hits}/{len(EVAL_QUERIES):<5d} | {int(np.mean(ctx_tokens)):9d}"
            )


if __name__ == "__main__":
    run_grid()
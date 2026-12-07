import time
import chromadb
from sentence_transformers import SentenceTransformer

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# ---------------------------------------------------------------------------
# 1. Realistic Multi-Entity Corpus (Chunks intentionally omit company/quarter)
# ---------------------------------------------------------------------------
DOCS = [
    {
        "doc_id": "acme_q3_2025",
        "company": "AcmeCorp",
        "period": "Q3 2025",
        "chunks": [
            (
                "Financial Highlights",
                "Revenue grew 14% over the previous quarter, while gross margin slipped to 61% due to GPU cluster expansion.",
                "This chunk is from AcmeCorp's Q3 2025 earnings report covering Q3 2025 revenue growth and gross margin decline from GPU spending.",
            ),
            (
                "Enterprise Churn",
                "Net dollar retention held steady at 118%, and enterprise churn stayed below 1.2% across annual contracts.",
                "This chunk is from AcmeCorp's Q3 2025 earnings report detailing Q3 2025 net dollar retention and enterprise churn.",
            ),
        ],
    },
    {
        "doc_id": "acme_q2_2025",
        "company": "AcmeCorp",
        "period": "Q2 2025",
        "chunks": [
            (
                "Financial Highlights",
                "Revenue grew 9% over the previous quarter, while gross margin improved to 67% after cloud storage optimization.",
                "This chunk is from AcmeCorp's Q2 2025 earnings report covering Q2 2025 revenue growth and gross margin improvement.",
            ),
            (
                "Enterprise Churn",
                "Net dollar retention dipped to 112%, and enterprise churn rose slightly to 2.1% during pricing migration.",
                "This chunk is from AcmeCorp's Q2 2025 earnings report detailing Q2 2025 retention and churn during pricing changes.",
            ),
        ],
    },
    {
        "doc_id": "betatech_q3_2025",
        "company": "BetaTech",
        "period": "Q3 2025",
        "chunks": [
            (
                "Financial Highlights",
                "Revenue grew 22% over the previous quarter, while gross margin reached 71% driven by self-serve API volume.",
                "This chunk is from BetaTech's Q3 2025 earnings report covering Q3 2025 revenue growth and 71% gross margin.",
            ),
            (
                "Enterprise Churn",
                "Net dollar retention jumped to 124%, and enterprise churn fell to 0.8% following the v4 platform launch.",
                "This chunk is from BetaTech's Q3 2025 earnings report detailing Q3 2025 retention and v4 churn reduction.",
            ),
        ],
    },
]

# 6 entity + period specific queries -> expected doc_id + required answer fact
EVAL_QUERIES = [
    ("What was AcmeCorp's gross margin in Q3 2025?", "acme_q3_2025", "61%"),
    ("What was AcmeCorp's gross margin in Q2 2025?", "acme_q2_2025", "67%"),
    ("What was BetaTech's gross margin in Q3 2025?", "betatech_q3_2025", "71%"),
    ("What was AcmeCorp's enterprise churn in Q2 2025?", "acme_q2_2025", "2.1%"),
    ("What was BetaTech's enterprise churn in Q3 2025?", "betatech_q3_2025", "0.8%"),
    ("What was AcmeCorp's net dollar retention in Q3 2025?", "acme_q3_2025", "118%"),
]


def build_records(mode: str):
    records = []
    for doc in DOCS:
        for idx, (section, raw, llm_summary) in enumerate(doc["chunks"]):
            if mode == "raw":
                text = raw
            elif mode == "metadata_prefix":
                text = f"[{doc['company']} | {doc['period']} | {section}] {raw}"
            elif mode == "contextual_summary":
                text = f"Context: {llm_summary}\n{raw}"
            records.append(
                {
                    "id": f"{doc['doc_id']}_{idx}",
                    "doc_id": doc["doc_id"],
                    "text": text,
                    "raw": raw,
                }
            )
    return records


def run_eval():
    client = chromadb.Client()
    print(f"{'Mode':20s} | {'Recall@1':>8} | {'WrongEntity@1':>13} | {'Recall@3':>8}")
    print("-" * 60)

    for mode in ["raw", "metadata_prefix", "contextual_summary"]:
        recs = build_records(mode)
        col = client.create_collection(name=f"{mode}_{int(time.time()*1000)}")
        embs = embed_model.encode([r["text"] for r in recs], normalize_embeddings=True).tolist()
        col.add(
            ids=[r["id"] for r in recs],
            documents=[r["text"] for r in recs],
            metadatas=[{"doc_id": r["doc_id"], "raw": r["raw"]} for r in recs],
            embeddings=embs,
        )

        r1, r3, wrong_entity = 0, 0, 0
        for q, expected_doc, expected_fact in EVAL_QUERIES:
            q_emb = embed_model.encode([q], normalize_embeddings=True).tolist()
            res = col.query(query_embeddings=q_emb, n_results=3)
            top_docs = [m["doc_id"] for m in res["metadatas"][0]]
            top_raws = [m["raw"] for m in res["metadatas"][0]]

            if top_docs[0] == expected_doc and expected_fact in top_raws[0]:
                r1 += 1
            else:
                wrong_entity += 1

            if any(d == expected_doc and expected_fact in raw for d, raw in zip(top_docs, top_raws)):
                r3 += 1

        print(
            f"{mode:20s} | {r1}/{len(EVAL_QUERIES):<6d} | "
            f"{wrong_entity}/{len(EVAL_QUERIES):<11d} | {r3}/{len(EVAL_QUERIES):<6d}"
        )


if __name__ == "__main__":
    run_eval()
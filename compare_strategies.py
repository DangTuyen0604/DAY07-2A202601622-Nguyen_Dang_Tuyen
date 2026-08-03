"""Compare the shared baselines under one fixed corpus/query/embedder contract."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from bench import load_benchmark, select_embedding_fn
from ingest import build_knowledge_base, chunk_document, load_documents
from src import FixedSizeChunker, HeadingChunker, RecursiveChunker, SentenceChunker

DATA_DIR = Path("data/k4_ecommerce")
OUTPUT_PATH = Path("report/strategy_comparison.json")
TOP_K = 3


def relevant(result, item) -> bool:
    return (
        result["metadata"].get("doc_id") == item["expected_doc_id"]
        and item["answer_marker"].casefold() in result["content"].casefold()
    )


def identities(results) -> list[tuple[str | None, int | None]]:
    return [
        (result["metadata"].get("doc_id"), result["metadata"].get("chunk_index"))
        for result in results
    ]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    embedding_fn = select_embedding_fn()
    backend = getattr(embedding_fn, "_backend_name", embedding_fn.__class__.__name__)
    queries = load_benchmark()
    documents = load_documents(DATA_DIR)

    # Shared baselines plus the two named member strategies in REPORT_NHOM.md.
    strategies = {
        "Baseline FixedSize": FixedSizeChunker(chunk_size=500, overlap=50),
        "Baseline Sentence": SentenceChunker(max_sentences_per_chunk=3),
        "Nguyễn Kim Quý — Heading": HeadingChunker(
            min_chunk_chars=60,
            max_chunk_chars=1200,
        ),
        "Nguyễn Đăng Tuyên — Recursive": RecursiveChunker(chunk_size=500),
    }

    output = {
        "embedding_backend": backend,
        "corpus": str(DATA_DIR),
        "query_count": len(queries),
        "comparison_scope": (
            "Shared baselines and the two named member strategies. Append only "
            "real outputs from the remaining members."
        ),
        "strategies": [],
    }

    print("=== CHECKPOINT 6 — SHARED STRATEGY COMPARISON ===")
    print(f"Embedding backend: {backend}")
    print("All rows use the same corpus, five queries, filters and embedding backend.\n")

    for strategy_index, (label, chunker) in enumerate(strategies.items(), start=1):
        chunk_documents = [
            chunk
            for document in documents
            for chunk in chunk_document(document, chunker)
        ]
        store = build_knowledge_base(
            DATA_DIR,
            embedding_fn=embedding_fn,
            chunker=chunker,
            collection_name=f"k4_cp6_strategy_{strategy_index}",
        )
        query_rows = []
        hits = 0
        ab_rows = []

        for query_number, item in enumerate(queries, start=1):
            metadata_filter = item.get("metadata_filter")
            results = store.search_with_filter(
                item["question"],
                top_k=TOP_K,
                metadata_filter=metadata_filter,
            )
            relevant_ranks = [
                rank
                for rank, result in enumerate(results, start=1)
                if relevant(result, item)
            ]
            hit = bool(relevant_ranks)
            hits += int(hit)
            query_rows.append(
                {
                    "query_number": query_number,
                    "chunk_level_hit": hit,
                    "relevant_ranks": relevant_ranks,
                    "top3": [
                        {
                            "rank": rank,
                            "score": float(result["score"]),
                            "doc_id": result["metadata"].get("doc_id"),
                            "chunk_index": result["metadata"].get("chunk_index"),
                            "relevant": relevant(result, item),
                        }
                        for rank, result in enumerate(results, start=1)
                    ],
                }
            )

            if item.get("filter_rationale") and metadata_filter:
                without_filter = store.search(item["question"], top_k=TOP_K)
                ab_rows.append(
                    {
                        "query_number": query_number,
                        "without_filter_hit": any(
                            relevant(result, item) for result in without_filter
                        ),
                        "with_filter_hit": hit,
                        "top3_identical": identities(without_filter) == identities(results),
                        "without_filter_top3": identities(without_filter),
                        "with_filter_top3": identities(results),
                    }
                )

        average_length = (
            sum(len(chunk.content) for chunk in chunk_documents) / len(chunk_documents)
            if chunk_documents
            else 0.0
        )
        row = {
            "label": label,
            "chunker": chunker.__class__.__name__,
            "parameters": {
                name: getattr(chunker, name)
                for name in (
                    "chunk_size",
                    "overlap",
                    "max_sentences_per_chunk",
                    "min_chunk_chars",
                    "max_chunk_chars",
                )
                if hasattr(chunker, name)
            },
            "chunk_count": len(chunk_documents),
            "average_chunk_length": average_length,
            "chunk_level_hits": hits,
            "provisional_points_without_real_llm": hits,
            "queries": query_rows,
            "filter_ab": ab_rows,
        }
        output["strategies"].append(row)
        ab_summary = ab_rows[0] if ab_rows else None
        print(
            f"{label}: chunks={row['chunk_count']}, avg_length={average_length:.1f}, "
            f"chunk_hits={hits}/5, provisional_points={hits}/10"
        )
        if ab_summary:
            print(
                "  filter A/B query 2: "
                f"without_hit={ab_summary['without_filter_hit']}, "
                f"with_hit={ab_summary['with_filter_hit']}, "
                f"top3_identical={ab_summary['top3_identical']}"
            )

    if backend == "mock embeddings fallback":
        output["limitation"] = (
            "Do not rank strategy quality from these mock scores. Compare chunk count, "
            "coherence, metadata behavior and provenance only."
        )
        print("\nWARNING: mock scores cannot determine which strategy is semantically best.")

    OUTPUT_PATH.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Saved comparison: {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Comparison failed: {error}", file=sys.stderr)
        raise SystemExit(1)

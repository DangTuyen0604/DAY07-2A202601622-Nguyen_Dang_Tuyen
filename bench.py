"""Checkpoint 5/6 benchmark runner for the K4 e-commerce policy corpus.

Every group member should keep the corpus, queries, embedder and reporting code
unchanged.  The marked chunker assignment in ``main`` is the strategy variable.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from textwrap import shorten
from typing import Any, Callable

from ingest import build_knowledge_base, chunk_document, load_documents
from src import (
    EMBEDDING_PROVIDER_ENV,
    LOCAL_EMBEDDING_MODEL,
    OPENAI_EMBEDDING_MODEL,
    KnowledgeBaseAgent,
    LocalEmbedder,
    OpenAIEmbedder,
    RecursiveChunker,
    _mock_embed,
)

DATA_DIR = Path("data/k4_ecommerce")
BENCHMARK_PATH = DATA_DIR / "benchmark_queries.json"
TOP_K = 3
RESULTS_PATH = Path("report/benchmark_results.json")


class FilteredSearchView:
    """Expose ``search`` while applying one benchmark query's metadata filter."""

    def __init__(self, store, metadata_filter: dict[str, Any] | None) -> None:
        self.store = store
        self.metadata_filter = metadata_filter

    def search(self, query: str, top_k: int = TOP_K) -> list[dict[str, Any]]:
        return self.store.search_with_filter(
            query,
            top_k=top_k,
            metadata_filter=self.metadata_filter,
        )


def select_embedding_fn() -> Callable[[str], list[float]]:
    """Select one explicit backend; never silently mix embedders in a benchmark."""

    provider = os.getenv(EMBEDDING_PROVIDER_ENV, "mock").strip().lower()
    if provider == "mock":
        return _mock_embed
    if provider == "local":
        model_name = os.getenv("LOCAL_EMBEDDING_MODEL", LOCAL_EMBEDDING_MODEL)
        try:
            return LocalEmbedder(model_name=model_name)
        except Exception as error:
            raise RuntimeError(
                "Local embedder is unavailable. Install requirements-local.txt "
                "and ensure the model checkpoint can be loaded."
            ) from error
    if provider == "openai":
        model_name = os.getenv("OPENAI_EMBEDDING_MODEL", OPENAI_EMBEDDING_MODEL)
        try:
            return OpenAIEmbedder(model_name=model_name)
        except Exception as error:
            raise RuntimeError(
                "OpenAI embedder is unavailable. Install openai and configure OPENAI_API_KEY."
            ) from error
    raise ValueError(f"Unsupported {EMBEDDING_PROVIDER_ENV} value: {provider!r}")


def load_benchmark() -> list[dict[str, Any]]:
    data = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
    queries = data.get("queries", [])
    if len(queries) != 5:
        raise ValueError(f"Checkpoint 5 requires exactly 5 queries, found {len(queries)}.")
    for index, item in enumerate(queries, start=1):
        required = {"question", "gold_answer", "expected_doc_id", "answer_marker"}
        missing = required - set(item)
        if missing:
            raise ValueError(f"Query {index} is missing fields: {sorted(missing)}")
    return queries


def extractive_demo_llm(prompt: str) -> str:
    """Return a context preview so CP5 runs without pretending a real LLM was used."""

    context = prompt.partition("Context:\n")[2].partition("\n\nQuestion:")[0]
    preview = " ".join(context.split())
    return "[Extractive demo; replace with the group's LLM for CP6] " + shorten(
        preview,
        width=320,
        placeholder="...",
    )


def describe_strategy(chunker: Any) -> str:
    """Build a readable strategy label without another member-specific setting."""

    parameter_names = ("chunk_size", "overlap", "max_sentences_per_chunk", "separators")
    parameters = [
        f"{name}={getattr(chunker, name)!r}"
        for name in parameter_names
        if hasattr(chunker, name)
    ]
    return f"{chunker.__class__.__name__}({', '.join(parameters)})"


def expected_chunk_indexes(
    documents,
    chunker,
    expected_doc_id: str,
    answer_marker: str,
) -> list[int]:
    for document in documents:
        if document.id != expected_doc_id:
            continue
        return [
            chunk.metadata["chunk_index"]
            for chunk in chunk_document(document, chunker)
            if answer_marker.casefold() in chunk.content.casefold()
        ]
    return []


def is_relevant(result: dict[str, Any], item: dict[str, Any]) -> bool:
    """Grade evidence at chunk level, not merely by matching the source doc_id."""

    return (
        result["metadata"].get("doc_id") == item["expected_doc_id"]
        and item["answer_marker"].casefold() in result["content"].casefold()
    )


def result_record(rank: int, result: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    metadata = result["metadata"]
    return {
        "rank": rank,
        "score": float(result["score"]),
        "doc_id": metadata.get("doc_id"),
        "chunk_index": metadata.get("chunk_index"),
        "relevant": is_relevant(result, item),
        "preview": shorten(
            " ".join(result["content"].split()),
            width=240,
            placeholder="...",
        ),
    }


def candidate_count(chunk_documents, metadata_filter: dict[str, Any] | None) -> int:
    if not metadata_filter:
        return len(chunk_documents)
    return sum(
        all(chunk.metadata.get(key) == value for key, value in metadata_filter.items())
        for chunk in chunk_documents
    )


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    queries = load_benchmark()
    embedding_fn = select_embedding_fn()

    # STRATEGY: this is the only line each member should change.
    chunker = RecursiveChunker(chunk_size=500)

    store = build_knowledge_base(
        DATA_DIR,
        embedding_fn=embedding_fn,
        chunker=chunker,
        collection_name="k4_checkpoint5_benchmark",
    )
    documents = load_documents(DATA_DIR)
    chunk_documents = [
        chunk
        for document in documents
        for chunk in chunk_document(document, chunker)
    ]
    backend = getattr(embedding_fn, "_backend_name", embedding_fn.__class__.__name__)
    strategy = describe_strategy(chunker)
    benchmark_result: dict[str, Any] = {
        "strategy": strategy,
        "embedding_backend": backend,
        "corpus": str(DATA_DIR),
        "document_count": len(documents),
        "chunk_count": store.get_collection_size(),
        "average_chunk_length": (
            sum(len(chunk.content) for chunk in chunk_documents) / len(chunk_documents)
            if chunk_documents
            else 0.0
        ),
        "agent_mode": "extractive_demo_not_scored_as_correct",
        "queries": [],
        "filter_ab": [],
    }

    print("=== CHECKPOINT 5/6 — STRATEGY BENCHMARK ===")
    print(f"Strategy: {strategy}")
    print(f"Embedding backend: {backend}")
    print(f"Corpus: {DATA_DIR} ({len(documents)} documents)")
    print(f"Loaded chunks: {store.get_collection_size()}")
    print(f"Benchmark queries: {len(queries)}")
    if backend == "mock embeddings fallback":
        print("WARNING: mock validates the pipeline only; do not use it for CP6 quality conclusions.")

    top3_hits = 0
    provisional_points = 0
    for query_index, item in enumerate(queries, start=1):
        question = item["question"]
        metadata_filter = item.get("metadata_filter")
        expected_indexes = expected_chunk_indexes(
            documents,
            chunker,
            item["expected_doc_id"],
            item["answer_marker"],
        )
        results = store.search_with_filter(
            question,
            top_k=TOP_K,
            metadata_filter=metadata_filter,
        )
        records = [
            result_record(rank, result, item)
            for rank, result in enumerate(results, start=1)
        ]
        relevant_ranks = [record["rank"] for record in records if record["relevant"]]
        top3_hit = bool(relevant_ranks)
        if top3_hit:
            top3_hits += 1

        # The bundled function is an extractive preview, not a real LLM.  A hit
        # can therefore earn at most 1 provisional point; 2 points require a
        # manually verified correct answer from the group's actual LLM.
        rubric_points = 1 if top3_hit else 0
        provisional_points += rubric_points

        print(f"\n--- Query {query_index}/5 ---")
        print(f"Question: {question}")
        print(f"Filter: {metadata_filter or 'None'}")
        print(f"Gold answer: {item['gold_answer']}")
        print(
            f"Expected: doc_id={item['expected_doc_id']}, "
            f"chunk_index={expected_indexes or 'marker not found'}"
        )
        print("Top-3:")
        for record in records:
            print(
                f"  {record['rank']}. score={record['score']:.4f} "
                f"doc_id={record['doc_id']} "
                f"chunk_index={record['chunk_index']} "
                f"relevant={'YES' if record['relevant'] else 'NO'}"
            )
            print(f"     preview={record['preview']}")

        search_view = FilteredSearchView(store, metadata_filter)
        agent = KnowledgeBaseAgent(store=search_view, llm_fn=extractive_demo_llm)
        agent_answer = agent.answer(question, top_k=TOP_K)
        print(f"Agent answer: {agent_answer}")
        print(
            f"Chunk-level verdict: {'HIT' if top3_hit else 'MISS'}; "
            f"relevant_ranks={relevant_ranks or 'none'}; "
            f"provisional_points={rubric_points}/2"
        )

        benchmark_result["queries"].append(
            {
                "query_number": query_index,
                "question": question,
                "metadata_filter": metadata_filter,
                "gold_answer": item["gold_answer"],
                "expected_doc_id": item["expected_doc_id"],
                "expected_chunk_indexes": expected_indexes,
                "answer_marker": item["answer_marker"],
                "candidate_count": candidate_count(chunk_documents, metadata_filter),
                "top3": records,
                "chunk_level_hit": top3_hit,
                "relevant_ranks": relevant_ranks,
                "agent_answer": agent_answer,
                "agent_correct": None,
                "provisional_points": rubric_points,
                "rubric_note": (
                    "A real LLM answer has not been manually graded; "
                    "the extractive demo cannot receive the second point."
                ),
            }
        )

        if item.get("filter_rationale") and metadata_filter:
            without_filter = store.search(question, top_k=TOP_K)
            without_records = [
                result_record(rank, result, item)
                for rank, result in enumerate(without_filter, start=1)
            ]
            without_ids = [
                (record["doc_id"], record["chunk_index"]) for record in without_records
            ]
            with_ids = [(record["doc_id"], record["chunk_index"]) for record in records]
            ab_record = {
                "query_number": query_index,
                "rationale": item["filter_rationale"],
                "without_filter": {
                    "candidate_count": candidate_count(chunk_documents, None),
                    "top3": without_records,
                    "chunk_level_hit": any(record["relevant"] for record in without_records),
                },
                "with_filter": {
                    "metadata_filter": metadata_filter,
                    "candidate_count": candidate_count(chunk_documents, metadata_filter),
                    "top3": records,
                    "chunk_level_hit": top3_hit,
                },
                "top3_identical": without_ids == with_ids,
            }
            benchmark_result["filter_ab"].append(ab_record)

            print("A/B metadata filter:")
            print(
                f"  without filter: candidates={ab_record['without_filter']['candidate_count']} "
                f"hit={ab_record['without_filter']['chunk_level_hit']}"
            )
            for record in without_records:
                print(
                    f"    {record['rank']}. score={record['score']:.4f} "
                    f"doc_id={record['doc_id']} chunk_index={record['chunk_index']} "
                    f"relevant={'YES' if record['relevant'] else 'NO'}"
                )
            print(
                f"  with filter: candidates={ab_record['with_filter']['candidate_count']} "
                f"hit={ab_record['with_filter']['chunk_level_hit']}"
            )
            print(f"  identical top-3: {ab_record['top3_identical']}")

    benchmark_result["summary"] = {
        "chunk_level_hits": top3_hits,
        "query_count": len(queries),
        "provisional_points": provisional_points,
        "maximum_points": len(queries) * 2,
        "limitation": (
            "Mock embeddings do not model semantics; scores are suitable only "
            "for pipeline, chunk coherence, metadata and provenance analysis."
            if backend == "mock embeddings fallback"
            else None
        ),
    }
    RESULTS_PATH.write_text(
        json.dumps(benchmark_result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("\n=== SUMMARY ===")
    print(f"Chunk-level top-3 hits: {top3_hits}/{len(queries)}")
    print(f"Provisional rubric points: {provisional_points}/{len(queries) * 2}")
    print(f"Saved evidence: {RESULTS_PATH}")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Benchmark failed: {error}", file=sys.stderr)
        raise SystemExit(1)

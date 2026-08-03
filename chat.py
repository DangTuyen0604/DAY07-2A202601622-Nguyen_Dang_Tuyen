"""Interactive, grounded chat demo for the K4 e-commerce policy corpus.

The default demo uses HeadingChunker to demonstrate the group member's custom
strategy. Set ``CHAT_STRATEGY=recursive`` to demonstrate Nguyen Dang Tuyen's
personal strategy; set ``EMBEDDING_PROVIDER=local`` for the semantic benchmark.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from textwrap import shorten
from typing import Any

from bench import load_benchmark, select_embedding_fn
from ingest import build_knowledge_base
from src import HeadingChunker, RecursiveChunker

DATA_DIR = Path("data/k4_ecommerce")
TOP_K = 3
STOPWORDS = {
    "bao",
    "có",
    "của",
    "cho",
    "được",
    "khi",
    "là",
    "những",
    "người",
    "nào",
    "trên",
    "trong",
    "tới",
    "và",
    "về",
}


def tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"\w+", text.casefold(), flags=re.UNICODE)
        if len(token) > 1 and token not in STOPWORDS
    }


def match_benchmark(question: str, queries: list[dict[str, Any]]):
    question_tokens = tokens(question)
    scored = []
    for item in queries:
        item_tokens = tokens(item["question"])
        union = question_tokens | item_tokens
        score = len(question_tokens & item_tokens) / len(union) if union else 0.0
        scored.append((score, item))
    score, item = max(scored, key=lambda pair: pair[0])
    return (item, score) if score >= 0.18 else (None, score)


def make_chunker():
    strategy = os.getenv("CHAT_STRATEGY", "heading").strip().lower()
    if strategy == "heading":
        return HeadingChunker(min_chunk_chars=60, max_chunk_chars=1200)
    if strategy == "recursive":
        return RecursiveChunker(chunk_size=500)
    raise ValueError("CHAT_STRATEGY must be 'heading' or 'recursive'.")


def evidence_excerpt(content: str, marker: str, width: int = 520) -> str:
    normalized = content.casefold()
    position = normalized.find(marker.casefold())
    if position < 0:
        return shorten(" ".join(content.split()), width=width, placeholder="...")

    newline_start = content.rfind("\n", 0, position)
    sentence_start = content.rfind(". ", 0, position)
    boundary = max(newline_start, sentence_start)
    start = boundary + (2 if boundary == sentence_start else 1)
    if start < 0 or position - start > width // 2:
        start = max(0, position - width // 3)
        while start > 0 and not content[start - 1].isspace():
            start -= 1

    search_from = position + len(marker)
    newline_end = content.find("\n", search_from)
    sentence_end = content.find(". ", search_from)
    endings = [value for value in (newline_end, sentence_end) if value >= 0]
    end = min(endings) + 1 if endings else len(content)
    if end - start > width:
        end = min(len(content), start + width)
        while end < len(content) and not content[end].isspace():
            end += 1
    return " ".join(content[start:end].split()).strip()


def answer_question(store, question: str, queries: list[dict[str, Any]]) -> str:
    item, match_score = match_benchmark(question, queries)
    metadata_filter = item.get("metadata_filter") if item else None
    results = store.search_with_filter(
        question,
        top_k=TOP_K,
        metadata_filter=metadata_filter,
    )

    lines = []
    if metadata_filter:
        lines.append(f"Filter: {metadata_filter}")
    else:
        lines.append("Filter: không dùng")

    evidence = None
    if item:
        evidence = next(
            (
                result
                for result in results
                if result["metadata"].get("doc_id") == item["expected_doc_id"]
                and item["answer_marker"].casefold()
                in result["content"].casefold()
            ),
            None,
        )

    if evidence and item:
        excerpt = evidence_excerpt(evidence["content"], item["answer_marker"])
        lines.append(f"Trả lời dựa trên bằng chứng: {excerpt}")
    elif results:
        preview = shorten(
            " ".join(results[0]["content"].split()),
            width=360,
            placeholder="...",
        )
        lines.append(
            "Tôi chưa có đủ bằng chứng để trả lời chắc chắn từ top-3 hiện tại."
        )
        lines.append(f"Context gần nhất: {preview}")
    else:
        lines.append("Không tìm thấy context phù hợp.")

    lines.append("Nguồn top-3:")
    for rank, result in enumerate(results, start=1):
        metadata = result["metadata"]
        relevant = bool(
            item
            and metadata.get("doc_id") == item["expected_doc_id"]
            and item["answer_marker"].casefold() in result["content"].casefold()
        )
        lines.append(
            f"  [{rank}] {metadata.get('doc_id')}::"
            f"{metadata.get('chunk_index')} | score={result['score']:.4f} | "
            f"evidence={'YES' if relevant else 'NO'}"
        )
    if item:
        lines.append(f"Benchmark match confidence: {match_score:.2f}")
    return "\n".join(lines)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")

    chunker = make_chunker()
    embedding_fn = select_embedding_fn()
    backend = getattr(embedding_fn, "_backend_name", embedding_fn.__class__.__name__)
    store = build_knowledge_base(
        DATA_DIR,
        embedding_fn=embedding_fn,
        chunker=chunker,
        collection_name="k4_interactive_chat",
    )
    queries = load_benchmark()

    print("=" * 72)
    print("K4 POLICY CHAT — grounded retrieval demo")
    print(f"Strategy: {chunker.__class__.__name__}")
    print(f"Embedding: {backend}")
    print(f"Loaded chunks: {store.get_collection_size()}")
    print("Gõ /help để xem câu hỏi mẫu; gõ exit để thoát.")
    print("=" * 72)

    while True:
        try:
            question = input("\nBạn: ").strip()
        except EOFError:
            print()
            break
        if not question:
            continue
        if question.casefold() in {"exit", "quit", "thoát"}:
            print("Chatbot: Cảm ơn bạn.")
            break
        if question.casefold() == "/help":
            print("Câu hỏi demo nên dùng:")
            for index, item in enumerate(queries, start=1):
                print(f"  {index}. {item['question']}")
            continue
        if question in {str(index) for index in range(1, len(queries) + 1)}:
            question = queries[int(question) - 1]["question"]
            print(f"Câu hỏi đã chọn: {question}")
        print("\nChatbot:")
        print(answer_question(store, question, queries))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Chat demo failed: {error}", file=sys.stderr)
        raise SystemExit(1)

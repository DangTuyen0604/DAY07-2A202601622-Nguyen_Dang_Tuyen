from __future__ import annotations

import re

from .chunking import RecursiveChunker


class HeadingChunker:
    """Split policy documents at Markdown headings or numbered sections.

    Long sections fall back to recursive splitting, with their heading repeated on
    each child chunk so that the later pieces do not lose section context.
    """

    HEADING_RE = re.compile(
        r"(?m)^(?:#{1,6}\s+\S.*|(?:[A-ZĐ]|[IVXLCDM]+|\d+(?:\.\d+)*)\.\s+\S.*)$"
    )

    def __init__(self, min_chunk_chars: int = 60, max_chunk_chars: int = 1200) -> None:
        self.min_chunk_chars = max(0, min_chunk_chars)
        self.max_chunk_chars = max(1, max_chunk_chars)

    def chunk(self, text: str) -> list[str]:
        if not text or not text.strip():
            return []

        matches = list(self.HEADING_RE.finditer(text))
        if not matches:
            return [text.strip()]

        sections: list[str] = []
        preamble = text[: matches[0].start()].strip()
        if preamble:
            sections.append(preamble)

        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            section = text[match.start() : end].strip()
            if section:
                sections.append(section)

        chunks: list[str] = []
        buffer = ""
        for section in sections:
            candidate = f"{buffer}\n\n{section}" if buffer else section
            if len(section) < self.min_chunk_chars:
                buffer = candidate
                continue
            chunks.extend(self._split_long_section(candidate))
            buffer = ""

        if buffer:
            if chunks:
                candidate = f"{chunks[-1]}\n\n{buffer}"
                if len(candidate) <= self.max_chunk_chars:
                    chunks[-1] = candidate
                else:
                    chunks.extend(self._split_long_section(buffer))
            else:
                chunks.extend(self._split_long_section(buffer))
        return chunks

    def _split_long_section(self, section: str) -> list[str]:
        if len(section) <= self.max_chunk_chars:
            return [section]

        heading, separator, body = section.partition("\n")
        if not separator or len(heading) + 3 >= self.max_chunk_chars:
            return RecursiveChunker(chunk_size=self.max_chunk_chars).chunk(section)

        body_size = self.max_chunk_chars - len(heading) - 2
        body_chunks = RecursiveChunker(chunk_size=body_size).chunk(body)
        return [f"{heading}\n\n{piece}" for piece in body_chunks]

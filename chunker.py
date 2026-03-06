"""
Text Chunking - Breaks policy/SOP documents into rules, instructions, and clauses.
"""
import re
from dataclasses import dataclass
from typing import List


@dataclass
class Chunk:
    text: str
    chunk_type: str
    index: int


def chunk_by_numbered_items(text: str) -> List[Chunk]:
    pattern = r'(?m)^\s*((?:\d+[.)]|\d+\.\d+[.)]|[a-z][.)]|[ivx]+[.)]|\*\s+|\-\s+))\s*(.+?)(?=^\s*(?:\d+[.)]|\d+\.\d+[.)]|[a-z][.)]|[ivx]+[.)]|\*\s+|\-\s+)|\Z)'
    chunks = []
    for i, m in enumerate(re.finditer(pattern, text, re.DOTALL | re.IGNORECASE)):
        content = m.group(2).strip()
        if len(content) > 20:
            chunks.append(Chunk(content, "clause", i))
    return chunks


def chunk_by_sentences(text: str) -> List[Chunk]:
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks, current, current_len = [], [], 0
    for s in (x.strip() for x in sentences if x.strip()):
        if current_len + len(s) > 400 or (current and current_len > 200):
            if current:
                chunks.append(Chunk(" ".join(current), "section", len(chunks)))
            current, current_len = [s], len(s)
        else:
            current.append(s)
            current_len += len(s)
    if current:
        chunks.append(Chunk(" ".join(current), "section", len(chunks)))
    return chunks


def chunk_document(text: str) -> List[Chunk]:
    if not text or not text.strip():
        return []
    text = text.strip()
    numbered = chunk_by_numbered_items(text)
    return numbered if len(numbered) >= 2 else chunk_by_sentences(text)

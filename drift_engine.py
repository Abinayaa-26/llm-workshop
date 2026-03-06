"""
Rule-based Drift Detection - No LLM, no API key, no Ollama.
Works entirely offline using text comparison.
"""
import re
import difflib
from dataclasses import dataclass, field
from typing import List, Tuple

from chunker import Chunk, chunk_document


@dataclass
class DriftItem:
    type: str
    old_text: str
    new_text: str
    impact: str
    action_needed: str


@dataclass
class DriftReport:
    summary: str
    items: List[DriftItem] = field(default_factory=list)
    raw_response: str = ""


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, _normalize(a), _normalize(b)).ratio()


def _find_best_match(chunk: Chunk, candidates: List[Chunk]) -> Tuple[int, float]:
    best_idx, best_ratio = -1, 0.0
    for i, c in enumerate(candidates):
        r = _similarity(chunk.text, c.text)
        if r > best_ratio:
            best_ratio, best_idx = r, i
    return best_idx, best_ratio


CONTRADICTION_PAIRS = [
    ("allowed", "not allowed"), ("permitted", "prohibited"), ("required", "optional"),
    ("must", "must not"), ("cannot", "can"), ("may not", "may"), ("prohibited", "allowed"),
]


def _check_contradiction(old_text: str, new_text: str) -> bool:
    old_l = old_text.lower()
    new_l = new_text.lower()
    for neg, pos in CONTRADICTION_PAIRS:
        if (neg in old_l and pos in new_l) or (pos in old_l and neg in new_l):
            return True
    return False


def detect_drift(old_doc: str, new_doc: str) -> DriftReport:
    """Rule-based drift detection - no external services."""
    old_chunks = chunk_document(old_doc)
    new_chunks = chunk_document(new_doc)

    if not old_chunks:
        return DriftReport(summary="Old document is empty or could not be chunked.")
    if not new_chunks:
        return DriftReport(summary="New document is empty or could not be chunked.")

    items: List[DriftItem] = []
    used_new = set()

    for oc in old_chunks:
        idx, sim = _find_best_match(oc, new_chunks)
        if idx < 0:
            continue
        nc = new_chunks[idx]
        if sim >= 0.95:
            used_new.add(idx)
            continue
        if sim < 0.3:
            items.append(DriftItem(
                type="REMOVAL",
                old_text=oc.text,
                new_text="",
                impact="Rule or clause may have been removed or significantly changed.",
                action_needed="Verify if this rule is still intended."
            ))
            continue
        if _check_contradiction(oc.text, nc.text):
            items.append(DriftItem(
                type="CONTRADICTION",
                old_text=oc.text,
                new_text=nc.text,
                impact="Old and new policies conflict.",
                action_needed="Resolve conflict and notify stakeholders."
            ))
        else:
            items.append(DriftItem(
                type="MODIFICATION",
                old_text=oc.text,
                new_text=nc.text,
                impact="Policy wording or rules have changed.",
                action_needed="Review and update any dependent documents."
            ))
        used_new.add(idx)

    for i, nc in enumerate(new_chunks):
        if i in used_new:
            continue
        idx, sim = _find_best_match(nc, old_chunks)
        if idx < 0 or sim < 0.4:
            items.append(DriftItem(
                type="ADDITION",
                old_text="",
                new_text=nc.text,
                impact="New rule or constraint added.",
                action_needed="Ensure teams are aware of the new requirement."
            ))

    summary = f"Found {len(items)} drift(s): {sum(1 for i in items if i.type == 'CONTRADICTION')} contradiction(s), {sum(1 for i in items if i.type == 'MODIFICATION')} modification(s), {sum(1 for i in items if i.type == 'ADDITION')} addition(s), {sum(1 for i in items if i.type == 'REMOVAL')} removal(s)." if items else "No significant drift detected."
    return DriftReport(summary=summary, items=items)

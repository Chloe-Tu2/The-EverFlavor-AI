"""The words people write in a review sheet's verdict column, read the same way by every script (2026-11-29).

The sheets grew different words (keep, yes, add; drop, no, skip), and two scripts once missed a reviewer's answer
because they only knew one of them. `verdict()` folds the usual words into three answers: "yes" (keep, add, use),
"no" (drop, skip, reject) and "fix" (keep after a correction). Anything else is "" (not answered), so a typo never
counts as an approval. See docs/governance/how_to_review.md.
"""
from __future__ import annotations

YES = frozenset({"yes", "y", "keep", "kept", "ok", "add", "approve", "approved", "accept", "use", "correct", "right"})
NO = frozenset({"no", "n", "drop", "skip", "reject", "rejected", "remove", "wrong", "delete", "not usable"})
FIX = frozenset({"fix", "fixed", "correct it"})


def verdict(word: object) -> str:
    """'yes', 'no', 'fix' or '' (no answer, or a word not on the lists)."""
    w = str(word or "").strip().lower().rstrip(".!")
    if w in ("nan", "none"):
        return ""
    return "yes" if w in YES else "no" if w in NO else "fix" if w in FIX else ""


def answered(row: dict, column: str = "verdict") -> bool:
    """The row has a known verdict and a reviewer's name."""
    return bool(verdict(row.get(column))) and bool(str(row.get("reviewer") or "").strip())

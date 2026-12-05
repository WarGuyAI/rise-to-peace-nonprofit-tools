"""Find likely duplicate people. Reports candidates. Never merges or deletes."""
from __future__ import annotations

from typing import Dict, List, Sequence

from .normalize import clean_email, clean_phone, name_key


def _pair_reasons(a: Dict[str, str], b: Dict[str, str]) -> List[str]:
    reasons = []
    ea, eb = clean_email(a.get("email", "")), clean_email(b.get("email", ""))
    if ea and ea == eb:
        reasons.append("same email")
    pa, pb = clean_phone(a.get("phone", "")), clean_phone(b.get("phone", ""))
    if pa and pa == pb:
        reasons.append("same phone")
    na, nb = name_key(a.get("name", "")), name_key(b.get("name", ""))
    if na and na == nb:
        reasons.append("same name")
    return reasons


def find_duplicates(rows: Sequence[Dict[str, str]]) -> List[dict]:
    """Return [{'rows': (i, j), 'reasons': [...], 'strength': 'strong'|'weak'}].

    Same email or phone is strong. Same name alone is weak and needs a human.
    Row numbers are 1-based data rows.
    """
    found = []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            reasons = _pair_reasons(rows[i], rows[j])
            if reasons:
                strong = any(r in ("same email", "same phone") for r in reasons)
                found.append({"rows": (i + 1, j + 1), "reasons": reasons,
                              "strength": "strong" if strong else "weak"})
    return found

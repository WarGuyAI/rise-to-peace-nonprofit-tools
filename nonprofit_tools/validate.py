"""Validate a CSV of people against simple, readable rules."""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class Issue:
    row: int  # 1-based data row (header is row 0)
    field: str
    message: str


def validate_rows(rows: Iterable[Dict[str, str]], required: Iterable[str] = ("name", "email")) -> List[Issue]:
    issues: List[Issue] = []
    required = list(required)
    for i, row in enumerate(rows, start=1):
        for field in required:
            if not (row.get(field) or "").strip():
                issues.append(Issue(i, field, "missing required value"))
        email = (row.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            issues.append(Issue(i, "email", "does not look like an email address"))
    return issues


def validate_csv(path: str, required: Iterable[str] = ("name", "email")) -> List[Issue]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        missing_cols = [c for c in required if c not in (reader.fieldnames or [])]
        if missing_cols:
            return [Issue(0, c, "required column is missing from the file") for c in missing_cols]
        return validate_rows(reader, required)

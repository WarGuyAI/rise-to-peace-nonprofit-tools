"""Normalize person records so duplicates can be found and reports stay clean."""
from __future__ import annotations

import re
import unicodedata

_WS = re.compile(r"\s+")


def clean_name(value: str) -> str:
    """Trim, collapse spaces, and title-case a name. Keeps accents."""
    value = unicodedata.normalize("NFC", value or "")
    value = _WS.sub(" ", value).strip()
    parts = []
    for word in value.split(" "):
        if not word:
            continue
        if "-" in word:
            word = "-".join(p[:1].upper() + p[1:].lower() for p in word.split("-"))
        elif word.lower().startswith(("mc", "o'")) and len(word) > 2:
            word = word[:1].upper() + word[1:2].lower() + word[2:3].upper() + word[3:].lower()
        else:
            word = word[:1].upper() + word[1:].lower()
        parts.append(word)
    return " ".join(parts)


def clean_email(value: str) -> str:
    """Lowercase and trim an email. Does not validate."""
    return (value or "").strip().lower()


def clean_phone(value: str, default_country_code: str = "1") -> str:
    """Return digits with a leading country code, or '' if too short."""
    digits = re.sub(r"\D", "", value or "")
    if not digits:
        return ""
    if len(digits) == 10:
        digits = default_country_code + digits
    return digits if len(digits) >= 11 else ""


def name_key(value: str) -> str:
    """Accent-free, lowercase key used to compare names."""
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", "", _WS.sub(" ", value).strip().lower())

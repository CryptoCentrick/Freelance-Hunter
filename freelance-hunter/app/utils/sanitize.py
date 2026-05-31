import re

import bleach

_WHITESPACE_RE = re.compile(r"\s+")


def sanitize_text(value: str, max_length: int = 12000) -> str:
    cleaned = bleach.clean(value, tags=[], attributes={}, strip=True)
    cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned[:max_length]


def compact_description(value: str, max_length: int = 1800) -> str:
    cleaned = sanitize_text(value, max_length=12000)
    if len(cleaned) <= max_length:
        return cleaned
    boundary = cleaned.rfind(" ", 0, max_length)
    if boundary < max_length * 0.6:
        boundary = max_length
    return cleaned[:boundary].strip()


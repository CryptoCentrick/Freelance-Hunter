import hashlib
import json
from typing import Any


def stable_hash(payload: dict[str, Any] | str) -> str:
    if isinstance(payload, str):
        serialized = payload
    else:
        serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def opportunity_fingerprint(
    platform: str,
    title: str,
    description: str,
    budget: float | None,
    client_name: str | None,
) -> str:
    compact = {
        "platform": platform.lower().strip(),
        "title": " ".join(title.lower().split()),
        "description": " ".join(description.lower().split())[:2000],
        "budget": budget,
        "client_name": (client_name or "").lower().strip(),
    }
    return stable_hash(compact)


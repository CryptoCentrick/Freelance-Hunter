from app.utils.hashing import opportunity_fingerprint, stable_hash


def test_stable_hash_is_order_independent() -> None:
    assert stable_hash({"a": 1, "b": 2}) == stable_hash({"b": 2, "a": 1})


def test_opportunity_fingerprint_changes_with_content() -> None:
    first = opportunity_fingerprint("upwork", "A", "description", 100, "Client")
    second = opportunity_fingerprint("upwork", "A", "different", 100, "Client")
    assert first != second


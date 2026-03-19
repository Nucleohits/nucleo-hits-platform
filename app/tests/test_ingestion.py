from app.services.ingestion import dedupe_hash


def test_dedupe_hash_stable():
    payload = {
        "object_name": "A",
        "event_type": "observation",
        "observed_at": "2024-01-01T00:00:00",
        "key_fact": "x",
    }
    h1 = dedupe_hash("mpc", payload)
    h2 = dedupe_hash("mpc", dict(payload))
    assert h1 == h2


def test_dedupe_hash_changes_on_core_data():
    a = dedupe_hash("mpc", {"object_name": "A", "event_type": "observation", "observed_at": "t1", "key_fact": "x"})
    b = dedupe_hash("mpc", {"object_name": "A", "event_type": "observation", "observed_at": "t1", "key_fact": "y"})
    assert a != b

from pruva.runtime import execute_run
from pruva.storage import SqliteStore


def test_sqlite_roundtrip(tmp_path):
    db = tmp_path / "pruva.db"
    store = SqliteStore(db)
    run = execute_run("checkout timeouts")
    store.save(run)
    reopened = SqliteStore(db)
    loaded = reopened.get(run.run_id)
    assert loaded is not None
    assert loaded.run_id == run.run_id
    assert len(loaded.claims) == len(run.claims)
    assert loaded.conflicts

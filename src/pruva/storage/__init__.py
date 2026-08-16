from __future__ import annotations

from pruva.storage.base import RunStore
from pruva.storage.memory import MemoryStore
from pruva.storage.sqlite import SqliteStore

_DEFAULT: RunStore | None = None


def default_store() -> RunStore:
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = SqliteStore()
    return _DEFAULT


def reset_default(store: RunStore | None = None) -> None:
    global _DEFAULT
    _DEFAULT = store if store is not None else MemoryStore()


__all__ = [
    "RunStore",
    "MemoryStore",
    "SqliteStore",
    "default_store",
    "reset_default",
]

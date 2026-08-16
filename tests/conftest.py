from pruva.storage import MemoryStore, reset_default


def pytest_configure():
    reset_default(MemoryStore())

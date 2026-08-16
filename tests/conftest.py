from pruva.otel import reset_spans
from pruva.storage import MemoryStore, reset_default


def pytest_configure():
    reset_default(MemoryStore())


def pytest_runtest_setup():
    reset_spans()

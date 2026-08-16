from benchmarks.run import run


def test_benchmark_runner_writes_real_numbers(tmp_path, monkeypatch):
    payload = run()
    assert payload["cases"] >= 10
    assert "pruva" in payload["summary"]
    assert payload["summary"]["pruva"]["token_cost"].startswith("N/A")
    assert payload["summary"]["single"]["wrong_action_rate"] >= payload["summary"]["pruva"]["wrong_action_rate"]

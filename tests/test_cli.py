"""Tests for the CLI wrapper."""

from __future__ import annotations

import json

from codeflow_poc.cli import main


def test_cli_demo_happy(capsys) -> None:
    assert main(["demo"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["status"] == "completed"
    assert "acceptance:passed" in output["quality"]
    assert output["metrics"]["token_usage"].startswith("not_measured")


def test_cli_demo_fault(capsys) -> None:
    assert main(["demo", "--fault", "missing_test_evidence"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert "acceptance:missing_evidence" in output["quality"]


def test_cli_specs(capsys) -> None:
    assert main(["specs"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["category_counts"] == {"constraints": 8, "architecture": 3, "product": 0}
    assert output["active"] == []
    assert len(output["pending_empty"]) == 11


def test_cli_no_command_returns_usage_error(capsys) -> None:
    assert main([]) == 2
    assert "usage:" in capsys.readouterr().out

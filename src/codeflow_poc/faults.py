"""Opt-in faults used for negative controls and regression demonstrations."""

from __future__ import annotations

FAULTS = ("missing_test_evidence",)


def validate_fault(fault: str | None) -> str | None:
    if fault is None or not str(fault).strip():
        return None
    value = str(fault).strip()
    if value not in FAULTS:
        raise ValueError(f"Unknown fault {value!r}; expected one of {FAULTS}")
    return value


def fault_applies(fault: str | None, node_id: str) -> bool:
    return fault == "missing_test_evidence" and node_id == "integration_test"

"""Environment-driven configuration for the CodeFlow POC."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    mode: str
    results_dir: Path
    data_dir: Path
    thresholds: dict[str, float | None] = field(default_factory=dict)


def get_settings() -> Settings:
    repo_root = Path(__file__).resolve().parents[2]
    results_env = os.getenv("RESULTS_DIR")
    data_env = os.getenv("POC_DATA_DIR")
    return Settings(
        mode=_validated_mode(os.getenv("DEMO_MODE", "deterministic")),
        results_dir=Path(results_env) if results_env else repo_root / "results",
        data_dir=Path(data_env) if data_env else repo_root / "data",
        thresholds={"exact_match": 1.0},
    )


def _validated_mode(value: str) -> str:
    if value != "deterministic":
        raise ValueError(
            f"Unsupported DEMO_MODE {value!r}; this POC implements deterministic mode only."
        )
    return value


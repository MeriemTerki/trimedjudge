from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .io import ROOT


@dataclass
class JudgeSpec:
    name: str
    backend: str
    model: str = ""
    base_url: str | None = None
    api_key_env: str = "OPENAI_API_KEY"


@dataclass
class ExperimentConfig:
    name: str
    split: str
    seed: int
    temperature: float
    max_tokens: int
    judges: list[JudgeSpec]
    bootstrap_resamples: int = 1000
    raw: dict[str, Any] = field(default_factory=dict)


def load_experiment_config(path: Path | None = None) -> ExperimentConfig:
    path = path or (ROOT / "configs" / "experiment.yaml")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    judges = [JudgeSpec(**spec) for spec in raw.get("judges", [])]
    return ExperimentConfig(
        name=raw["name"],
        split=raw.get("split", "pilot"),
        seed=int(raw.get("seed", 0)),
        temperature=float(raw.get("temperature", 0)),
        max_tokens=int(raw.get("max_tokens", 256)),
        judges=judges,
        bootstrap_resamples=int(raw.get("bootstrap_resamples", 1000)),
        raw=raw,
    )

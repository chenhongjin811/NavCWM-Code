"""Metric aggregation & Markdown summary tables for Target-Bench evaluation CSVs."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

# Official upstream TUM-AVS/target-bench segment_model_results_*.csv columns.
OFFICIAL_METRICS = ("overall_score", "ade", "fde", "miss_rate", "se", "ac")


def load_target_bench_csv(path: str | Path) -> list[dict[str, Any]]:
    """Load per-segment records from upstream Target-Bench ``segment_model_results_*.csv``."""

    with open(Path(path), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_eval_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def aggregate_target_bench(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute mean/median/std across Target-Bench per-segment evaluation records."""

    summary: dict[str, Any] = {"count": len(records), "metrics": {}}
    for key in OFFICIAL_METRICS:
        vals: list[float] = []
        for r in records:
            raw = r.get(key)
            if raw is None or raw == "":
                continue
            val = float(raw)
            if np.isfinite(val):
                vals.append(val)
        if vals:
            summary["metrics"][key] = {
                "mean": round(float(np.mean(vals)), 4),
                "median": round(float(np.median(vals)), 4),
                "std": round(float(np.std(vals)), 4),
                "n": len(vals),
            }
    return summary


def format_markdown_table(arms: Mapping[str, Mapping[str, Any]]) -> str:
    """Format Target-Bench summary metrics into a clean GitHub Markdown table."""

    header = "| Method | N | WO ↑ | ADE (m) ↓ | FDE (m) ↓ | MR (%) ↓ | SE ↑ | AC ↑ |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---:|"
    lines = [header, sep]
    for arm_name, agg in arms.items():
        m = agg.get("metrics") or {}

        def _fmt(k: str, digits: int = 4) -> str:
            return f"{m[k]['mean']:.{digits}f}" if k in m else "—"

        lines.append(
            f"| {arm_name} | {agg.get('count', 0)} | "
            f"{_fmt('overall_score')} | {_fmt('ade')} | {_fmt('fde')} | "
            f"{_fmt('miss_rate', 2)} | {_fmt('se')} | {_fmt('ac')} |"
        )
    return "\n".join(lines)

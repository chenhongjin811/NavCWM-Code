"""Metric aggregation & Markdown/LaTeX summary tables for Target-Bench."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

CORE_METRICS = ("WO", "WO_n", "WO_p", "WO_g", "ATE", "RPE_trans", "RPE_rot")


def aggregate_target_bench(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute mean and count across Target-Bench per-scene evaluation records."""

    summary: dict[str, Any] = {"count": len(records), "metrics": {}}
    for key in CORE_METRICS:
        vals = [
            float(r[key])
            for r in records
            if key in r and r[key] is not None and np.isfinite(float(r[key]))
        ]
        if vals:
            summary["metrics"][key] = {
                "mean": round(float(np.mean(vals)), 4),
                "median": round(float(np.median(vals)), 4),
                "std": round(float(np.std(vals)), 4),
                "n": len(vals),
            }
    return summary


def load_eval_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def format_markdown_table(arms: Mapping[str, Mapping[str, Any]]) -> str:
    """Format multi-arm Target-Bench summary metrics into a clean GitHub Markdown table."""

    header = "| Method / Arm | N | WO ↑ | WO_n ↑ | WO_p ↑ | WO_g ↑ | ATE ↓ | RPE_t ↓ | RPE_r ↓ |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---:|---:|"
    lines = [header, sep]
    for arm_name, agg in arms.items():
        m = agg.get("metrics") or {}
        def _fmt(k: str) -> str:
            return f"{m[k]['mean']:.4f}" if k in m else "—"
        lines.append(
            f"| {arm_name} | {agg.get('count', 0)} | "
            f"{_fmt('WO')} | {_fmt('WO_n')} | {_fmt('WO_p')} | {_fmt('WO_g')} | "
            f"{_fmt('ATE')} | {_fmt('RPE_trans')} | {_fmt('RPE_rot')} |"
        )
    return "\n".join(lines)

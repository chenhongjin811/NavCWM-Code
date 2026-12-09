"""Bridge to the official upstream ``TUM-AVS/target-bench`` VGGT-Omega evaluator.

NavCWM does not vendor Target-Bench evaluator code or VGGT-Omega weights.
Clone https://github.com/TUM-AVS/target-bench separately and pass
``target_bench_repo`` (or set ``NAVCWM_TARGET_BENCH_REPO``).
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any, Sequence


def build_target_bench_eval_command(
    *,
    target_bench_repo: str | Path,
    wm_videos_dir: str | Path,
    segments_dir: str | Path,
    out_dir: str | Path,
    python_bin: str = "python3",
    backbone: str = "vggt_omega",
    gt_trajectory_scope: str = "current_to_end",
    checkpoint_path: str | Path | None = None,
    models: Sequence[str] | None = None,
    no_plots: bool = True,
) -> list[str]:
    """Construct the exact CLI command for upstream ``evaluation/evaluate.py``."""

    eval_py = Path(target_bench_repo).expanduser() / "evaluation" / "evaluate.py"
    cmd = [
        python_bin,
        str(eval_py),
        "--backbone",
        backbone,
        "--segments_dir",
        str(Path(segments_dir).expanduser()),
        "--wm_videos_dir",
        str(Path(wm_videos_dir).expanduser()),
        "--output_dir",
        str(Path(out_dir).expanduser()),
        "--gt_trajectory_scope",
        gt_trajectory_scope,
    ]
    if checkpoint_path:
        cmd.extend(["--checkpoint_path", str(Path(checkpoint_path).expanduser())])
    if models:
        cmd.extend(["--models", *[str(m) for m in models]])
    if no_plots:
        cmd.append("--no_plots")
    return cmd


def run_target_bench_eval(
    *,
    wm_videos_dir: str | Path,
    segments_dir: str | Path,
    out_dir: str | Path,
    target_bench_repo: str | Path | None = None,
    python_bin: str | None = None,
    backbone: str = "vggt_omega",
    gt_trajectory_scope: str = "current_to_end",
    checkpoint_path: str | Path | None = None,
    models: Sequence[str] | None = None,
    no_plots: bool = True,
    device: str = "cuda:0",
) -> dict[str, Any]:
    """Invoke unmodified upstream ``TUM-AVS/target-bench/evaluation/evaluate.py``."""

    raw_repo = str(target_bench_repo).strip() if target_bench_repo is not None else os.environ.get("NAVCWM_TARGET_BENCH_REPO", "").strip()
    if not raw_repo:
        raise FileNotFoundError(
            "Target-Bench evaluator not found. Clone https://github.com/TUM-AVS/target-bench "
            "and set NAVCWM_TARGET_BENCH_REPO."
        )
    repo = Path(raw_repo).expanduser()
    eval_py = repo / "evaluation" / "evaluate.py"
    if not eval_py.is_file():
        raise FileNotFoundError(
            f"Target-Bench evaluator not found at {eval_py}. Clone https://github.com/TUM-AVS/target-bench "
            "and set NAVCWM_TARGET_BENCH_REPO."
        )
    py = python_bin or os.environ.get("NAVCWM_TARGET_BENCH_PYTHON", "python3")
    ckpt = checkpoint_path or os.environ.get("NAVCWM_VGGT_OMEGA_CHECKPOINT") or None
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    cmd = build_target_bench_eval_command(
        target_bench_repo=repo,
        wm_videos_dir=Path(wm_videos_dir).expanduser().resolve(),
        segments_dir=Path(segments_dir).expanduser().resolve(),
        out_dir=out,
        python_bin=py,
        backbone=backbone,
        gt_trajectory_scope=gt_trajectory_scope,
        checkpoint_path=Path(ckpt).expanduser().resolve() if ckpt else None,
        models=models,
        no_plots=no_plots,
    )
    env = os.environ.copy()
    if device.startswith("cuda:"):
        env["CUDA_VISIBLE_DEVICES"] = device.split(":", 1)[1]
    proc = subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Target-Bench eval failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
    return {"ok": True, "output_dir": str(out), "command": cmd, "stdout_tail": proc.stdout[-1000:]}

"""Bridge to the official upstream ``TUM-AVS/target-bench`` VGGT-Omega evaluator.

NavCWM does NOT vendor non-commercial VGGT-Omega weights or evaluator source.
Install ``target-bench`` separately and point ``NAVCWM_TARGET_BENCH_REPO`` to it.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any


def run_target_bench_eval(
    *,
    generated_videos_dir: str | Path,
    dataset_root: str | Path,
    out_dir: str | Path,
    target_bench_repo: str | Path | None = None,
    python_bin: str | None = None,
    mode: str = "current_to_end",
    device: str = "cuda:0",
) -> dict[str, Any]:
    """Invoke the official upstream Target-Bench VGGT-Omega evaluator cleanly."""

    repo = Path(target_bench_repo or os.environ.get("NAVCWM_TARGET_BENCH_REPO", "")).expanduser()
    if not str(repo) or not repo.is_dir():
        raise FileNotFoundError(
            "Target-Bench evaluator repo not found. Clone https://github.com/TUM-AVS/target-bench "
            "and set NAVCWM_TARGET_BENCH_REPO."
        )
    py = python_bin or os.environ.get("NAVCWM_TARGET_BENCH_PYTHON", "python3")
    out = Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    cmd = [
        py,
        "-m",
        "target_bench.evaluate",
        "--generated_dir",
        str(Path(generated_videos_dir).resolve()),
        "--dataset_dir",
        str(Path(dataset_root).resolve()),
        "--output_dir",
        str(out),
        "--segment_mode",
        mode,
    ]
    env = os.environ.copy()
    if device.startswith("cuda:"):
        env["CUDA_VISIBLE_DEVICES"] = device.split(":", 1)[1]
    proc = subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Target-Bench eval failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
    return {"ok": True, "output_dir": str(out), "stdout_tail": proc.stdout[-1000:]}

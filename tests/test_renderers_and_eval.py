"""Unit tests for NavCWM Proxy-to-RGB adapters and Target-Bench evaluation bridge."""

from __future__ import annotations

import csv
from pathlib import Path

from navcwm.evaluation import (
    aggregate_target_bench,
    build_target_bench_eval_command,
    format_markdown_table,
    load_target_bench_csv,
)
from navcwm.renderers import VideoRenderRequest, get_renderer


def test_renderer_registry_and_command_builders(tmp_path: Path) -> None:
    ref = tmp_path / "current.png"
    proxy = tmp_path / "proxy.mp4"
    out = tmp_path / "out.mp4"
    ref.write_bytes(b"png")
    proxy.write_bytes(b"mp4")

    req = VideoRenderRequest(
        scene_id="sample_083",
        proxy_video=proxy,
        out_video=out,
        first_frame_image=ref,
        k_history_frames=5,
        prompt_override="Move to the plant and stop.",
        seed=42,
    )

    for name in ("minimax_h3", "solar_renderer", "edenlive"):
        renderer = get_renderer(name, model_dir=tmp_path / "weights", repo_dir=tmp_path / "repo")
        cmd = renderer.build_command(req)
        assert isinstance(cmd, list) and len(cmd) >= 4
        assert any(str(out) in str(tok) for tok in cmd)

    # Unset env vars must NOT degrade to Path(".") or bogus "--lora_path ."
    import pytest
    for name in ("minimax_h3", "solar_renderer", "edenlive"):
        r_unset = get_renderer(name)
        assert r_unset.model_dir is None
        cmd = r_unset.build_command(req)
        assert "--lora_path" not in cmd
        with pytest.raises(FileNotFoundError):
            r_unset.render(req)


def test_target_bench_eval_command_matches_upstream(tmp_path: Path) -> None:
    cmd = build_target_bench_eval_command(
        target_bench_repo=tmp_path / "target-bench",
        wm_videos_dir=tmp_path / "wm_videos",
        segments_dir=tmp_path / "Benchmark",
        out_dir=tmp_path / "eval_out",
        checkpoint_path=tmp_path / "vggt_omega_1b_512.pt",
        models=["run1"],
    )
    assert cmd[1].endswith("evaluation/evaluate.py")
    assert "--backbone" in cmd and "vggt_omega" in cmd
    assert "--gt_trajectory_scope" in cmd and "current_to_end" in cmd
    assert "--models" in cmd and "run1" in cmd


def test_aggregate_target_bench_csv_and_markdown_table(tmp_path: Path) -> None:
    csv_path = tmp_path / "segment_model_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["segment", "model", "overall_score", "ade", "fde", "miss_rate", "se", "ac"])
        w.writerow(["seg_1", "NavCWM_MiniMax-H3", "0.60", "0.40", "0.70", "0.0", "0.50", "1.0"])
        w.writerow(["seg_2", "NavCWM_MiniMax-H3", "0.40", "0.60", "0.90", "20.0", "0.30", "0.8"])

    records = load_target_bench_csv(csv_path)
    summary = aggregate_target_bench(records)
    assert summary["count"] == 2
    assert abs(summary["metrics"]["overall_score"]["mean"] - 0.50) < 1e-6
    assert abs(summary["metrics"]["ade"]["mean"] - 0.50) < 1e-6
    assert abs(summary["metrics"]["miss_rate"]["mean"] - 10.0) < 1e-6

    md = format_markdown_table({"NavCWM w/ MiniMax-H3": summary})
    assert "NavCWM w/ MiniMax-H3" in md
    assert "0.5000" in md

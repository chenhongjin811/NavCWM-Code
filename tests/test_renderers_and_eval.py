"""Unit tests for NavCWM Proxy-to-RGB renderer adapters and Target-Bench metrics."""

from __future__ import annotations

from pathlib import Path

from navcwm.evaluation import aggregate_target_bench, format_markdown_table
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


def test_aggregate_target_bench_and_markdown_table() -> None:
    records = [
        {"WO": 0.60, "ATE": 0.40, "RPE_trans": 0.10, "RPE_rot": 1.0},
        {"WO": 0.40, "ATE": 0.60, "RPE_trans": 0.20, "RPE_rot": 2.0},
    ]
    summary = aggregate_target_bench(records)
    assert summary["count"] == 2
    assert abs(summary["metrics"]["WO"]["mean"] - 0.50) < 1e-6
    assert abs(summary["metrics"]["ATE"]["mean"] - 0.50) < 1e-6

    md = format_markdown_table({"NavCWM w/ MiniMax-H3": summary})
    assert "NavCWM w/ MiniMax-H3" in md
    assert "0.5000" in md

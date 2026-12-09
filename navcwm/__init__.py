"""NavCWM: Navigation Code World Model — Evaluation & Proxy-to-RGB Rendering Suite."""

__version__ = "1.0.0"

from .evaluation import aggregate_target_bench, format_markdown_table, run_target_bench_eval
from .renderers import (
    EdenLiveRenderer,
    MiniMaxH3Renderer,
    RenderCanvas,
    SolarRenderer,
    VideoRenderer,
    VideoRenderRequest,
    VideoRenderResult,
    build_environment_prompt,
    get_renderer,
)

__all__ = [
    "__version__",
    "RenderCanvas",
    "VideoRenderRequest",
    "VideoRenderResult",
    "VideoRenderer",
    "build_environment_prompt",
    "EdenLiveRenderer",
    "MiniMaxH3Renderer",
    "SolarRenderer",
    "get_renderer",
    "aggregate_target_bench",
    "format_markdown_table",
    "run_target_bench_eval",
]

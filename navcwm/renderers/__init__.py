"""Pluggable Proxy-to-RGB video renderer adapters for NavCWM."""

from .base import (
    RenderCanvas,
    VideoRenderRequest,
    VideoRenderResult,
    VideoRenderer,
    build_environment_prompt,
)
from .edenlive import EdenLiveRenderer
from .minimax_h3 import MiniMaxH3Renderer
from .solar_renderer import SolarRenderer

_RENDERERS = {
    "edenlive": EdenLiveRenderer,
    "minimax_h3": MiniMaxH3Renderer,
    "solar_renderer": SolarRenderer,
}


def get_renderer(name: str, **kwargs) -> VideoRenderer:
    key = str(name or "minimax_h3").strip().lower()
    cls = _RENDERERS.get(key)
    if cls is None:
        raise ValueError(f"Unknown renderer {name!r}; expected one of {sorted(_RENDERERS)}")
    return cls(**kwargs)


__all__ = [
    "RenderCanvas",
    "VideoRenderRequest",
    "VideoRenderResult",
    "VideoRenderer",
    "build_environment_prompt",
    "EdenLiveRenderer",
    "MiniMaxH3Renderer",
    "SolarRenderer",
    "get_renderer",
]

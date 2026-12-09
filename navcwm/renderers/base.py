"""Base VideoRenderer protocol & environment-aware prompt builder (fixes P0-5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class RenderCanvas:
    width: int
    height: int
    fps: int
    frames: int


@dataclass(frozen=True)
class VideoRenderRequest:
    scene_id: str
    proxy_video: Path
    out_video: Path
    first_frame_image: Path | None = None
    past_video: Path | None = None
    k_history_frames: int = 5
    environment: str = "indoor"  # "indoor" | "outdoor" | "mixed"
    prompt_override: str | None = None
    seed: int = 42
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class VideoRenderResult:
    renderer: str
    ok: bool
    out_video: Path
    duration_s: float
    canvas: RenderCanvas
    prompt_used: str
    meta: dict[str, Any] = field(default_factory=dict)


def build_environment_prompt(
    environment: str = "indoor",
    *,
    prompt_override: str | None = None,
) -> str:
    """Build an environment-consistent rendering prompt (never forces 'indoor' on outdoor scenes)."""

    if prompt_override and prompt_override.strip():
        return prompt_override.strip()
    env = str(environment or "indoor").strip().lower()
    if env == "outdoor":
        return (
            "First-person photorealistic handheld navigation video strictly following the 3D "
            "structural proxy geometry and camera motion. Preserve the outdoor lighting, sky, "
            "ground texture, foliage, and architectural details from the reference frame."
        )
    if env == "mixed":
        return (
            "First-person photorealistic handheld navigation video strictly following the 3D "
            "structural proxy geometry and camera motion. Preserve the natural lighting, "
            "materials, and spatial layout from the reference frame."
        )
    return (
        "First-person photorealistic handheld navigation video strictly following the 3D "
        "structural proxy geometry and camera motion. Preserve the indoor environment, "
        "lighting, furniture textures, and room layout from the reference frame."
    )


class VideoRenderer(Protocol):
    name: str
    canvas: RenderCanvas

    def load(self, device: str = "cuda:0") -> None: ...
    def render(self, req: VideoRenderRequest) -> VideoRenderResult: ...
    def close(self) -> None: ...

"""MiniMax-H3 (native K-step history + white-box proxy) video renderer adapter.

Fixes P0-5 from legacy scripts:
  - Uses environment-aware prompts (never hardcodes indoor prompt on outdoor scenes).
  - Defaults ``append_style_reference=False`` so style-reference suffix never conflicts
    with temporal video continuation.
  - Supports explicit ``text_device`` / ``generation_device`` and ``gpu_only_decode``.

Note: Check ``THIRD_PARTY_NOTICES.md`` for upstream MiniMax-H3 license restrictions.
"""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from navcwm.utils import chmod_tree_readable
from .base import RenderCanvas, VideoRenderRequest, VideoRenderResult, build_environment_prompt


class MiniMaxH3Renderer:
    name = "minimax_h3"
    canvas = RenderCanvas(width=960, height=544, fps=24, frames=129)

    def __init__(
        self,
        *,
        model_dir: str | Path | None = None,
        repo_dir: str | Path | None = None,
        python_bin: str | None = None,
        k_history_frames: int = 5,
        append_style_reference: bool = False,
        gpu_only_decode: bool = True,
        text_device: str | None = None,
    ) -> None:
        self.model_dir = Path(model_dir or os.environ.get("NAVCWM_MINIMAX_H3_MODEL_DIR", ""))
        self.repo_dir = Path(repo_dir or os.environ.get("NAVCWM_MINIMAX_H3_REPO_DIR", ""))
        self.python_bin = python_bin or os.environ.get("NAVCWM_MINIMAX_H3_PYTHON", "python3")
        self.k_history_frames = int(k_history_frames)
        self.append_style_reference = bool(append_style_reference)
        self.gpu_only_decode = bool(gpu_only_decode)
        self.text_device = text_device
        self._device = "cuda:0"

    def load(self, device: str = "cuda:0") -> None:
        self._device = device

    def close(self) -> None:
        return None

    def build_prompt(self, req: VideoRenderRequest) -> str:
        prompt = build_environment_prompt(req.environment, prompt_override=req.prompt_override)
        if self.append_style_reference:
            prompt = f"{prompt} Match the exact visual style of the reference image."
        return prompt

    def build_command(self, req: VideoRenderRequest) -> list[str]:
        k = int(req.k_history_frames if req.k_history_frames is not None else self.k_history_frames)
        prompt = self.build_prompt(req)
        cmd = [
            self.python_bin,
            str(self.repo_dir / "infer.py"),
            "--model_dir",
            str(self.model_dir),
            "--proxy_video",
            str(req.proxy_video),
            "--output",
            str(req.out_video),
            "--prompt",
            prompt,
            "--width",
            str(self.canvas.width),
            "--height",
            str(self.canvas.height),
            "--fps",
            str(self.canvas.fps),
            "--k_history_frames",
            str(k),
            "--seed",
            str(req.seed),
            "--generation_device",
            self._device,
            "--text_device",
            self.text_device or self._device,
        ]
        if req.past_video is not None and k > 0:
            cmd.extend(["--past_video", str(req.past_video)])
        if req.first_frame_image is not None:
            cmd.extend(["--first_frame_image", str(req.first_frame_image)])
        if self.gpu_only_decode:
            cmd.append("--gpu_only_decode")
        return cmd

    def render(self, req: VideoRenderRequest) -> VideoRenderResult:
        t0 = time.monotonic()
        prompt = self.build_prompt(req)
        req.out_video.parent.mkdir(parents=True, exist_ok=True)
        cmd = self.build_command(req)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"MiniMax-H3 render failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
        if req.out_video.is_file():
            chmod_tree_readable(req.out_video)
        return VideoRenderResult(
            renderer=self.name,
            ok=req.out_video.is_file(),
            out_video=req.out_video,
            duration_s=time.monotonic() - t0,
            canvas=self.canvas,
            prompt_used=prompt,
            meta={
                "device": self._device,
                "k_history_frames": req.k_history_frames,
                "append_style_reference": self.append_style_reference,
            },
        )

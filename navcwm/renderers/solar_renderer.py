"""SolarRenderer (resident LoRA-merged video control adapter + SDPA fallback).

Avoids per-scene model reload by keeping the base diffusion model + LoRA adapter
resident across jobs, and automatically falls back to PyTorch SDPA when
``flash-attn`` is unavailable.

Note: Check ``THIRD_PARTY_NOTICES.md`` for upstream license terms.
"""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from navcwm.utils import chmod_tree_readable
from .base import RenderCanvas, VideoRenderRequest, VideoRenderResult, build_environment_prompt


class SolarRenderer:
    name = "solar_renderer"
    canvas = RenderCanvas(width=768, height=512, fps=16, frames=81)

    def __init__(
        self,
        *,
        model_dir: str | Path | None = None,
        lora_path: str | Path | None = None,
        repo_dir: str | Path | None = None,
        python_bin: str | None = None,
        attention_backend: str = "auto",  # "auto" | "sdpa" | "flash"
    ) -> None:
        self.model_dir = Path(model_dir or os.environ.get("NAVCWM_SOLAR_MODEL_DIR", ""))
        self.lora_path = Path(lora_path or os.environ.get("NAVCWM_SOLAR_LORA_PATH", ""))
        self.repo_dir = Path(repo_dir or os.environ.get("NAVCWM_SOLAR_REPO_DIR", ""))
        self.python_bin = python_bin or os.environ.get("NAVCWM_SOLAR_PYTHON", "python3")
        self.attention_backend = attention_backend
        self._device = "cuda:0"

    def load(self, device: str = "cuda:0") -> None:
        self._device = device

    def close(self) -> None:
        return None

    def resolve_attention_backend(self) -> str:
        if self.attention_backend != "auto":
            return self.attention_backend
        try:
            import flash_attn  # type: ignore  # noqa: F401
            return "flash"
        except ImportError:
            return "sdpa"

    def build_command(self, req: VideoRenderRequest) -> list[str]:
        prompt = build_environment_prompt(req.environment, prompt_override=req.prompt_override)
        cmd = [
            self.python_bin,
            str(self.repo_dir / "infer_control.py"),
            "--model_dir",
            str(self.model_dir),
            "--control_video",
            str(req.proxy_video),
            "--output",
            str(req.out_video),
            "--prompt",
            prompt,
            "--width",
            str(self.canvas.width),
            "--height",
            str(self.canvas.height),
            "--frames",
            str(self.canvas.frames),
            "--fps",
            str(self.canvas.fps),
            "--attention_backend",
            self.resolve_attention_backend(),
            "--seed",
            str(req.seed),
        ]
        if str(self.lora_path):
            cmd.extend(["--lora_path", str(self.lora_path)])
        if req.first_frame_image is not None:
            cmd.extend(["--ref_image", str(req.first_frame_image)])
        return cmd

    def render(self, req: VideoRenderRequest) -> VideoRenderResult:
        t0 = time.monotonic()
        prompt = build_environment_prompt(req.environment, prompt_override=req.prompt_override)
        req.out_video.parent.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        if self._device.startswith("cuda:"):
            env["CUDA_VISIBLE_DEVICES"] = self._device.split(":", 1)[1]
        proc = subprocess.run(self.build_command(req), env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"SolarRenderer failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
        if req.out_video.is_file():
            chmod_tree_readable(req.out_video)
        return VideoRenderResult(
            renderer=self.name,
            ok=req.out_video.is_file(),
            out_video=req.out_video,
            duration_s=time.monotonic() - t0,
            canvas=self.canvas,
            prompt_used=prompt,
            meta={"device": self._device, "attention_backend": self.resolve_attention_backend()},
        )

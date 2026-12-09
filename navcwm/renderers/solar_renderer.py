"""SolarRenderer subprocess adapter (LoRA-conditioned proxy-to-RGB video control).

Invokes upstream ``Enderfga/SolarRenderer`` (``infer_control.py``) via subprocess
using paths configured through ``NAVCWM_SOLAR_*`` environment variables, with
automatic SDPA fallback when ``flash-attn`` is unavailable.

Note: Check ``THIRD_PARTY_NOTICES.md`` for upstream license terms.
"""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from navcwm.utils import chmod_tree_readable
from .base import RenderCanvas, VideoRenderRequest, VideoRenderResult, build_environment_prompt


def _opt_path(value: str | Path | None, env_var: str) -> Path | None:
    raw = str(value).strip() if value is not None else os.environ.get(env_var, "").strip()
    return Path(raw).expanduser() if raw else None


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
        self.model_dir = _opt_path(model_dir, "NAVCWM_SOLAR_MODEL_DIR")
        self.lora_path = _opt_path(lora_path, "NAVCWM_SOLAR_LORA_PATH")
        self.repo_dir = _opt_path(repo_dir, "NAVCWM_SOLAR_REPO_DIR")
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
        script = str(self.repo_dir / "infer_control.py") if self.repo_dir else "<set NAVCWM_SOLAR_REPO_DIR>/infer_control.py"
        model_arg = str(self.model_dir) if self.model_dir else "<set NAVCWM_SOLAR_MODEL_DIR>"
        cmd = [
            self.python_bin,
            script,
            "--model_dir",
            model_arg,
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
        if self.lora_path is not None:
            cmd.extend(["--lora_path", str(self.lora_path)])
        if req.first_frame_image is not None:
            cmd.extend(["--ref_image", str(req.first_frame_image)])
        return cmd

    def _validate(self, req: VideoRenderRequest) -> None:
        if self.repo_dir is None or not (self.repo_dir / "infer_control.py").is_file():
            raise FileNotFoundError(
                "SolarRenderer repo not found. Clone Enderfga/SolarRenderer and set NAVCWM_SOLAR_REPO_DIR."
            )
        if self.model_dir is None or not self.model_dir.exists():
            raise FileNotFoundError("SolarRenderer weights not found. Set NAVCWM_SOLAR_MODEL_DIR.")
        if self.lora_path is not None and not self.lora_path.exists():
            raise FileNotFoundError(f"SolarRenderer LoRA path not found: {self.lora_path}")
        if not req.proxy_video.is_file():
            raise FileNotFoundError(f"Proxy video not found: {req.proxy_video}")
        if req.first_frame_image is not None and not req.first_frame_image.is_file():
            raise FileNotFoundError(f"Reference image not found: {req.first_frame_image}")

    def render(self, req: VideoRenderRequest) -> VideoRenderResult:
        self._validate(req)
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

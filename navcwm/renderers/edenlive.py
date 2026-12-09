"""EdenLive (Apache-2.0 globally open) subprocess video renderer adapter.

Invokes upstream ``VAST-AI-Research/EdenLive`` (Wan2.2-Fun-5B-Control,
``examples/wan2.2_fun/predict_v2v_control.py``) via subprocess at 832x480 @ 16 FPS
(81 frames) with zero regional license restrictions.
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


class EdenLiveRenderer:
    name = "edenlive"
    canvas = RenderCanvas(width=832, height=480, fps=16, frames=81)

    def __init__(
        self,
        *,
        model_dir: str | Path | None = None,
        repo_dir: str | Path | None = None,
        python_bin: str | None = None,
        num_inference_steps: int = 30,
        guidance_scale: float = 5.0,
    ) -> None:
        self.model_dir = _opt_path(model_dir, "NAVCWM_EDENLIVE_MODEL_DIR")
        self.repo_dir = _opt_path(repo_dir, "NAVCWM_EDENLIVE_REPO_DIR")
        self.python_bin = python_bin or os.environ.get("NAVCWM_EDENLIVE_PYTHON", "python3")
        self.num_inference_steps = int(num_inference_steps)
        self.guidance_scale = float(guidance_scale)
        self._device = "cuda:0"

    def load(self, device: str = "cuda:0") -> None:
        self._device = device

    def close(self) -> None:
        return None

    def build_command(self, req: VideoRenderRequest) -> list[str]:
        prompt = build_environment_prompt(req.environment, prompt_override=req.prompt_override)
        script = (
            str(self.repo_dir / "examples" / "wan2.2_fun" / "predict_v2v_control.py")
            if self.repo_dir
            else "<set NAVCWM_EDENLIVE_REPO_DIR>/examples/wan2.2_fun/predict_v2v_control.py"
        )
        model_arg = str(self.model_dir) if self.model_dir else "<set NAVCWM_EDENLIVE_MODEL_DIR>"
        cmd = [
            self.python_bin,
            script,
            "--model_path",
            model_arg,
            "--control_video",
            str(req.proxy_video),
            "--prompt",
            prompt,
            "--output_path",
            str(req.out_video),
            "--height",
            str(self.canvas.height),
            "--width",
            str(self.canvas.width),
            "--num_frames",
            str(self.canvas.frames),
            "--fps",
            str(self.canvas.fps),
            "--num_inference_steps",
            str(self.num_inference_steps),
            "--guidance_scale",
            str(self.guidance_scale),
            "--seed",
            str(req.seed),
        ]
        if req.first_frame_image is not None:
            cmd.extend(["--ref_image", str(req.first_frame_image)])
        return cmd

    def _validate(self, req: VideoRenderRequest) -> None:
        script = (
            self.repo_dir / "examples" / "wan2.2_fun" / "predict_v2v_control.py"
            if self.repo_dir is not None
            else None
        )
        if script is None or not script.is_file():
            raise FileNotFoundError(
                "EdenLive repo not found. Clone VAST-AI-Research/EdenLive and set NAVCWM_EDENLIVE_REPO_DIR."
            )
        if self.model_dir is None or not self.model_dir.exists():
            raise FileNotFoundError("EdenLive weights not found. Set NAVCWM_EDENLIVE_MODEL_DIR.")
        if not req.proxy_video.is_file():
            raise FileNotFoundError(f"Proxy video not found: {req.proxy_video}")
        if req.first_frame_image is not None and not req.first_frame_image.is_file():
            raise FileNotFoundError(f"Reference image not found: {req.first_frame_image}")

    def render(self, req: VideoRenderRequest) -> VideoRenderResult:
        self._validate(req)
        t0 = time.monotonic()
        prompt = build_environment_prompt(req.environment, prompt_override=req.prompt_override)
        req.out_video.parent.mkdir(parents=True, exist_ok=True)
        cmd = self.build_command(req)
        env = os.environ.copy()
        if self._device.startswith("cuda:"):
            env["CUDA_VISIBLE_DEVICES"] = self._device.split(":", 1)[1]
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"EdenLive render failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
        if req.out_video.is_file():
            chmod_tree_readable(req.out_video)
        return VideoRenderResult(
            renderer=self.name,
            ok=req.out_video.is_file(),
            out_video=req.out_video,
            duration_s=time.monotonic() - t0,
            canvas=self.canvas,
            prompt_used=prompt,
            meta={"device": self._device, "steps": self.num_inference_steps},
        )

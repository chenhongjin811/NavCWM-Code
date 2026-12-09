"""MiniMax-H3 (CodeVideoModel ``cvm.video`` K-step proxy-conditioned) renderer adapter.

Wraps upstream ``code-video-model/CodeVideoModel`` (``cvm.video.generate``) with
``MiniMax-H3-ref2va`` weights at 960x544 @ 24 FPS (124 frames, default K=5) via
a subprocess call to the configured CVM Python environment.

Note: Check ``THIRD_PARTY_NOTICES.md`` for upstream MiniMax-H3 license restrictions.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

from navcwm.utils import chmod_tree_readable
from .base import RenderCanvas, VideoRenderRequest, VideoRenderResult, build_environment_prompt

_CVM_RUNNER_SNIPPET = (
    "import json, sys, importlib; from pathlib import Path; "
    "cfg = json.loads(sys.argv[1]); "
    "vm = importlib.import_module('cvm.video'); "
    "vm.generate("
    "Path(cfg['proxy']), Path(cfg['current']), cfg['prompt'], Path(cfg['model_dir']), Path(cfg['out_video']), "
    "seed=int(cfg['seed']), keep_steps=int(cfg['keep_steps']), "
    "text_device=cfg['text_device'], generation_device=cfg['generation_device'])"
)


def _opt_path(value: str | Path | None, env_var: str) -> Path | None:
    raw = str(value).strip() if value is not None else os.environ.get(env_var, "").strip()
    return Path(raw).expanduser() if raw else None


class MiniMaxH3Renderer:
    name = "minimax_h3"
    canvas = RenderCanvas(width=960, height=544, fps=24, frames=124)

    def __init__(
        self,
        *,
        model_dir: str | Path | None = None,
        repo_dir: str | Path | None = None,
        python_bin: str | None = None,
        k_history_frames: int = 5,
        text_device: str = "cuda:0",
    ) -> None:
        self.model_dir = _opt_path(model_dir, "NAVCWM_MINIMAX_H3_MODEL_DIR")
        self.repo_dir = _opt_path(repo_dir, "NAVCWM_MINIMAX_H3_REPO_DIR")
        self.python_bin = python_bin or os.environ.get("NAVCWM_MINIMAX_H3_PYTHON", "python3")
        self.k_history_frames = int(k_history_frames)
        self.text_device = text_device
        self._device = "cuda:1"

    def load(self, device: str = "cuda:1") -> None:
        self._device = device

    def close(self) -> None:
        return None

    def build_prompt(self, req: VideoRenderRequest) -> str:
        return build_environment_prompt(req.environment, prompt_override=req.prompt_override)

    def build_command(self, req: VideoRenderRequest) -> list[str]:
        k = int(req.k_history_frames if req.k_history_frames is not None else self.k_history_frames)
        payload = {
            "proxy": str(req.proxy_video),
            "current": str(req.first_frame_image) if req.first_frame_image is not None else "",
            "prompt": self.build_prompt(req),
            "model_dir": str(self.model_dir) if self.model_dir is not None else "<set NAVCWM_MINIMAX_H3_MODEL_DIR>",
            "out_video": str(req.out_video),
            "seed": int(req.seed),
            "keep_steps": k,
            "text_device": self.text_device,
            "generation_device": self._device,
        }
        return [self.python_bin, "-c", _CVM_RUNNER_SNIPPET, json.dumps(payload)]

    def _validate(self, req: VideoRenderRequest) -> None:
        if self.model_dir is None or not self.model_dir.is_dir():
            raise FileNotFoundError(
                "MiniMax-H3-ref2va model directory not set or missing. "
                "Pass --model-root or set NAVCWM_MINIMAX_H3_MODEL_DIR (see docs/SETUP.md)."
            )
        if self.repo_dir is not None and not self.repo_dir.is_dir():
            raise FileNotFoundError(f"NAVCWM_MINIMAX_H3_REPO_DIR does not exist: {self.repo_dir}")
        if not req.proxy_video.is_file():
            raise FileNotFoundError(f"Proxy video not found: {req.proxy_video}")
        if req.first_frame_image is None or not req.first_frame_image.is_file():
            raise FileNotFoundError(f"Reference current frame image is required and must exist: {req.first_frame_image}")

    def render(self, req: VideoRenderRequest) -> VideoRenderResult:
        self._validate(req)
        t0 = time.monotonic()
        prompt = self.build_prompt(req)
        req.out_video.parent.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        if self.repo_dir is not None:
            prev = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = f"{self.repo_dir}{os.pathsep}{prev}" if prev else str(self.repo_dir)
        proc = subprocess.run(self.build_command(req), env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"MiniMax-H3 (cvm.video) failed (rc={proc.returncode}): {proc.stderr[-1500:]}")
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
                "text_device": self.text_device,
                "generation_device": self._device,
                "k_history_frames": req.k_history_frames,
            },
        )

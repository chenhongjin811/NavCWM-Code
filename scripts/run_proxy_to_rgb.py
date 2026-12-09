#!/usr/bin/env python3
"""Run NavCWM Proxy-to-RGB video inference on Target-Bench geometry proxies.

Wraps frozen zero-shot video generators (MiniMax-H3, SolarRenderer, EdenLive)
using the official Target-Bench caption and a fixed scene-preservation template.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from navcwm.renderers import VideoRenderRequest, get_renderer

# Fixed rendering instruction template shared verbatim across all 125 Target-Bench segments.
DEFAULT_STYLE_TEMPLATE = (
    "The provided image is the source scene and initial camera view. "
    "Preserve the environment, its layout, natural lighting and objects, "
    "including the navigation target described in the instruction: {caption}. "
    "Follow the proxy video for camera motion and timing, keeping the original "
    "navigation instruction. Do not replace the environment or invent additional "
    "people or vehicles. Any motion extrapolated beyond the observed prefix is "
    "a generation hypothesis, not observed ground truth."
)


def format_target_bench_prompt(caption: str) -> str:
    clean = " ".join(caption.strip().split())
    return DEFAULT_STYLE_TEMPLATE.format(caption=clean)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Run NavCWM Proxy-to-RGB inference via MiniMax-H3, SolarRenderer, or EdenLive."
    )
    p.add_argument("--renderer", choices=("minimax_h3", "solar_renderer", "edenlive"), default="minimax_h3")
    p.add_argument("--proxy-mp4", type=Path, required=True, help="Untextured 3D geometry proxy MP4")
    p.add_argument("--current-frame", type=Path, required=True, help="Target-Bench <segment>_current_frame.png")
    p.add_argument("--caption-file", type=Path, required=True, help="Target-Bench <segment>_caption.txt")
    p.add_argument("--output-mp4", type=Path, required=True, help="Output photorealistic rollout MP4")
    p.add_argument("--seed", type=int, default=42, help="Random seed (paper uses 42; 3-seed uses 42/123/456)")
    p.add_argument("--keep-steps", type=int, default=5, help="History/proxy conditioning steps K (default: 5)")
    p.add_argument("--steps", type=int, default=20, help="Diffusion denoising steps (default: 20)")
    p.add_argument("--device", default="cuda:0", help="Generation CUDA device")
    p.add_argument("--dry-run", action="store_true", help="Print the resolved prompt and command without executing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    caption = args.caption_file.read_text(encoding="utf-8").strip()
    prompt = format_target_bench_prompt(caption)

    renderer = get_renderer(args.renderer)
    renderer.load(device=args.device)

    req = VideoRenderRequest(
        scene_id=args.proxy_mp4.stem,
        proxy_video=args.proxy_mp4,
        out_video=args.output_mp4,
        first_frame_image=args.current_frame,
        k_history_frames=args.keep_steps,
        prompt_override=prompt,
        seed=args.seed,
        extra={"steps": args.steps},
    )

    if args.dry_run:
        cmd = renderer.build_command(req)
        print(json.dumps({"renderer": args.renderer, "prompt": prompt, "command": cmd}, indent=2))
        return

    res = renderer.render(req)
    print(json.dumps({"ok": res.ok, "out_video": str(res.out_video), "duration_s": round(res.duration_s, 2)}, indent=2))
    if not res.ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

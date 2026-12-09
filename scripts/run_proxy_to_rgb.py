#!/usr/bin/env python3
"""Run NavCWM Proxy-to-RGB video inference on Target-Bench geometry proxies.

Unified CLI over ``navcwm.renderers`` (``minimax_h3`` via ``cvm.video.generate``,
``solar_renderer``, and ``edenlive``). See ``docs/SETUP.md`` for setup details.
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
    """Combine the official Target-Bench caption with the fixed rendering template."""

    clean = " ".join(caption.strip().split())
    style = DEFAULT_STYLE_TEMPLATE.format(caption=clean)
    return f"{clean}\n\n{style}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Run NavCWM Proxy-to-RGB inference via MiniMax-H3 (cvm.video), SolarRenderer, or EdenLive."
    )
    p.add_argument("--renderer", choices=("minimax_h3", "solar_renderer", "edenlive"), default="minimax_h3")
    p.add_argument("--proxy-mp4", type=Path, required=True, help="Untextured 3D geometry proxy MP4")
    p.add_argument("--current-frame", type=Path, required=True, help="Target-Bench <segment>_current_frame.png")
    p.add_argument("--caption-file", type=Path, required=True, help="Target-Bench <segment>_caption.txt")
    p.add_argument("--output-mp4", type=Path, required=True, help="Output photorealistic rollout MP4")
    p.add_argument(
        "--model-root",
        type=Path,
        default=None,
        help="Model weights dir (defaults to NAVCWM_MINIMAX_H3_MODEL_DIR / NAVCWM_*_MODEL_DIR)",
    )
    p.add_argument("--seed", type=int, default=42, help="Random seed (Table I: 42; 3-seed: 42, 123, 456)")
    p.add_argument("--keep-steps", type=int, default=5, help="Proxy/history conditioning steps K (default: 5)")
    p.add_argument("--text-device", default="cuda:0", help="CUDA device for MiniMax-H3 text encoder (default: cuda:0)")
    p.add_argument(
        "--generation-device",
        default=None,
        help="Generation CUDA device (defaults to cuda:1 for minimax_h3, cuda:0 for single-GPU renderers)",
    )
    p.add_argument("--dry-run", action="store_true", help="Print resolved prompt and backend command without executing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if not args.caption_file.is_file():
        raise FileNotFoundError(f"Caption file not found: {args.caption_file}")

    caption = args.caption_file.read_text(encoding="utf-8").strip()
    prompt = format_target_bench_prompt(caption)

    kwargs: dict[str, object] = {}
    if args.model_root is not None:
        kwargs["model_dir"] = args.model_root
    if args.renderer == "minimax_h3":
        kwargs["text_device"] = args.text_device
        kwargs["k_history_frames"] = args.keep_steps

    gen_device = args.generation_device or ("cuda:1" if args.renderer == "minimax_h3" else "cuda:0")
    renderer = get_renderer(args.renderer, **kwargs)
    renderer.load(device=gen_device)
    req = VideoRenderRequest(
        scene_id=args.proxy_mp4.stem,
        proxy_video=args.proxy_mp4,
        out_video=args.output_mp4,
        first_frame_image=args.current_frame,
        k_history_frames=args.keep_steps,
        prompt_override=prompt,
        seed=args.seed,
    )

    if args.dry_run:
        print(json.dumps({"renderer": args.renderer, "prompt": prompt, "command": renderer.build_command(req)}, indent=2))
        return

    res = renderer.render(req)
    print(json.dumps({"ok": res.ok, "out_video": str(res.out_video), "duration_s": round(res.duration_s, 2)}, indent=2))
    if not res.ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

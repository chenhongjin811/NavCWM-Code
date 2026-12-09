# Third-Party Notices and License Compliance

NavCWM itself is released under the **Apache License, Version 2.0** (`LICENSE`).
NavCWM does **not** redistribute any third-party model weights, benchmark media,
or non-permissive upstream code. Below are the licenses and usage terms for
bundled browser assets and optional external backends that users may install
independently.

## Bundled Browser Asset

| Component | Version | License | Location |
|---|---|---|---|
| **Three.js** (`mrdoob/three.js`) | r160 | MIT | `navcwm/code_space/studio/vendor/three/` (`LICENSE` included) |

## Optional External Backends (Not Redistributed)

| Component | Upstream | License | Important Notes |
|---|---|---|---|
| **EdenLive** *(Recommended global generative backend)* | `VAST-AI-Research/EdenLive` | Code: Apache-2.0; offline Wan weights: Apache-2.0 (`clip`: MIT; `vision-encoder`: Meta DINOv3) | Globally permissible Apache-2.0 generative video renderer for NavCWM structural proxies. |
| **MiniMax-H3** | `MiniMaxAI/MiniMax-H3` | **MiniMax H3 Community License Agreement** | **Territorial Restriction:** Excludes the EU, UK, South Korea, and USA ("Excluded Territories"). Users in excluded territories must not download or run MiniMax-H3 weights; use EdenLive or a custom renderer instead. |
| **SolarRenderer** | `Enderfga/SolarRenderer` | Code: Apache-2.0; LoRA weights: **MiniMax H3 Community License** | Subject to the same MiniMax-H3 territorial restrictions above. |
| **CodeVideoModel (`cvm`)** | `code-video-model/CodeVideoModel` | Apache-2.0 | Optional reference adapter; NavCWM implements its own modular `K`-step renderer interface. |
| **Pi3 / Pi3X** | `yyfz/Pi3` | BSD 3-Clause | Optional monocular metric geometry perception backend. |
| **SAM 3** | `facebookresearch/sam3` | Meta SAM License | Optional semantic segmentation backend. Section 1.b.ii requires acknowledging SAM Materials in publications using SAM outputs. |
| **gsplat** | `nerfstudio-project/gsplat` | Apache-2.0 | Recommended open 3D Gaussian Splatting rasterizer for the reconstructive Data Engine backend. |
| **Target-Bench** | `TUM-AVS/target-bench` | Evaluation code: MIT; vendored VGGT-Omega: **FAIR Noncommercial Research License v1** | External benchmark and evaluator; never vendored by NavCWM. |
| **Playwright & Chromium** | `microsoft/playwright` | Apache-2.0 / BSD-3 | Installed by the user via `python -m playwright install chromium`. |

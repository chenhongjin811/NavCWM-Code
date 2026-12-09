# Third-Party Notices and License Compliance

NavCWM itself is released under the **Apache License, Version 2.0** (`LICENSE`).
NavCWM does **not** redistribute any third-party model weights, benchmark media,
or non-permissive upstream code. Below are the licenses and usage terms for
optional external backends that users install independently.

## External Backends (Not Redistributed)

| Component | Upstream | License | Important Notes |
|---|---|---|---|
| **EdenLive** *(Recommended global generative backend)* | `VAST-AI-Research/EdenLive` | Code: Apache-2.0; offline Wan weights: Apache-2.0 (`clip`: MIT; `vision-encoder`: Meta DINOv3) | Globally permissible Apache-2.0 generative video renderer for NavCWM structural proxies. |
| **CodeVideoModel (`cvm`)** | `code-video-model/CodeVideoModel` | Apache-2.0 | Upstream `cvm.video` runner used for `MiniMax-H3-ref2va` (`K=5`) proxy-conditioned rendering. |
| **MiniMax-H3** | `MiniMaxAI/MiniMax-H3` | **MiniMax H3 Community License Agreement** | **Territorial Restriction:** Excludes the EU, UK, South Korea, and USA ("Excluded Territories"). Users in excluded territories must not download or run MiniMax-H3 weights; use EdenLive or a custom renderer instead. |
| **SolarRenderer** | `Enderfga/SolarRenderer` | Code: Apache-2.0; LoRA weights: **MiniMax H3 Community License** | Subject to the same MiniMax-H3 territorial restrictions above. |
| **Target-Bench** | `TUM-AVS/target-bench` | Evaluation code: MIT; vendored VGGT-Omega: **FAIR Noncommercial Research License v1** | External benchmark and evaluator; never vendored by NavCWM. |

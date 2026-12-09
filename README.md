<div align="center">

# Navigation Code World Model (NavCWM)

### Decoupling Semantic Path Planning from Visual Rendering

<p>
  <a href="https://arxiv.org/abs/2611.41729"><img src="https://img.shields.io/badge/arXiv-2611.41729-b31b1b?style=for-the-badge&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://chenhongjin811.github.io/NavCWM/"><img src="https://img.shields.io/badge/Project_Page-NavCWM-059669?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="https://huggingface.co/datasets/chenhongjin811/NavCWM"><img src="https://img.shields.io/badge/HF_Dataset-NavCWM-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="Hugging Face Dataset"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge" alt="License: Apache-2.0"></a>
</p>

</div>

<p align="center">
  <img src="assets/fig1_teaser.png" alt="NavCWM Overview" width="100%">
</p>

**NavCWM** decouples programmatic 3D scene modeling and semantic path planning from visual rendering via executable **Three.js** scene code. From partial egocentric observations, an agent harness synthesizes and verifies code with separate visual and collision layers before deterministic planning. The same verified program drives frozen zero-shot video generators (`MiniMax-H3`, `SolarRenderer`, `EdenLive`) via untextured 3D proxies, or serves as an executable 3DGS spatial memory for real-world goal navigation.

---

## Quickstart

```bash
pip install -e ".[dev]"
pytest -q
```

### 1. Verify Official Target-Bench Metrics (1 Command)

Downloads the 3-seed & cross-renderer rollouts from [huggingface.co/datasets/chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM), checks SHA-256 hashes, and evaluates verbatim with unmodified upstream [TUM-AVS/target-bench](https://github.com/TUM-AVS/target-bench) (`VGGT-Omega-1B-512`, `current_to_end`):

```bash
bash scripts/verify_target_bench.sh \
  --target-bench-repo /path/to/target-bench \
  --segments-dir /path/to/target-bench/dataset/Benchmark \
  --checkpoint /path/to/vggt_omega_1b_512.pt \
  --renderer minimax_h3   # or: edenlive | solar_renderer | all
```

### 2. Proxy-to-RGB Video Inference

Download `target_bench/proxies/proxies_125.tar` from the [HF Dataset](https://huggingface.co/datasets/chenhongjin811/NavCWM) and run any frozen renderer adapter (`minimax_h3`, `solar_renderer`, `edenlive`; wraps upstream renderer repos/weights via `NAVCWM_*` env vars, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)):

```bash
python scripts/run_proxy_to_rgb.py \
  --renderer minimax_h3 \
  --proxy-mp4 ./NavCWM_Proxies/<segment>.mp4 \
  --current-frame /path/to/Benchmark/<segment>/<segment>_current_frame.png \
  --caption-file /path/to/Benchmark/<segment>/<segment>_caption.txt \
  --output-mp4 ./out/<segment>.mp4 --seed 42 --keep-steps 5
```

*(Add `--dry-run` to preview the resolved prompt and command without GPU execution.)*

---

## Main Results

### Target-Bench (125 Segments, `VGGT-Omega-1B-512`)

| Method | Training-Free | WO ↑ | ADE ↓ | FDE ↓ | MR (%) ↓ | SE ↑ | AC ↑ |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Wan2.2-5B (FT, Ref.)<sup>†</sup> | × | 0.478 | 0.400 | 0.915 | 9.0 | 0.393 | 0.834 |
| Wan2.2-Flash<sup>†</sup> | ✓ | 0.385 | 0.718 | 1.297 | 22.3 | 0.309 | 0.767 |
| MiniMax-H3 (Base, No Proxy) | ✓ | 0.277 | 0.959 | 1.650 | 35.2 | 0.204 | 0.576 |
| **NavCWM w/ MiniMax-H3 (`seed=42`)** | ✓ | **0.503** | 0.530 | 0.820 | **11.3** | **0.430** | **0.903** |
| **NavCWM w/ MiniMax-H3 (3-Seed Mean ± Std)** | ✓ | **0.5008 ± 0.0029** | 0.5303 ± 0.0016 | 0.8321 ± 0.0115 | 11.35 ± 0.34 | 0.4267 ± 0.0040 | 0.9023 ± 0.0007 |
| **NavCWM w/ SolarRenderer (`seed=42`)** | ✓ | 0.496 | **0.503** | 0.848 | **11.3** | 0.424 | 0.851 |
| **NavCWM w/ EdenLive (`seed=42`)** | ✓ | 0.494 | 0.559 | **0.818** | 12.2 | 0.424 | 0.849 |

*<sup>†</sup>Reported in Target-Bench. NavCWM uses the causal first-to-current prefix (*I*<sub>1:t</sub>; no future frames, GT trajectories, or GT scale) with frozen video generators. 3-seed verification spans `seeds 42 / 123 / 456` (`ddof=1`).*

### 3DGS-to-Code Spatial Memory (*n* = 100 queries/scene)

| Scene | Method | SR@1m (%) ↑ | SPL (%) ↑ | Tokens ↓ |
|---|---|:---:|:---:|:---:|
| Indoor Lab (16 × 16 m) | ReMEmbR / **NavCWM** | 77 / **81** | 72.5 / **78.1** | 120k / **69k** |
| Outdoor Park (77 × 33 m) | ReMEmbR / **NavCWM** | 51 / **73** | 48.4 / **68.5** | 156k / **48k** |

---

## Release Status

- [x] Paper ([arXiv:2611.41729](https://arxiv.org/abs/2611.41729)) & Interactive Demos ([Project Page](https://chenhongjin811.github.io/NavCWM/))
- [x] Official Target-Bench Rollouts (3-seed + cross-renderer) & 125 Proxies ([HF Dataset](https://huggingface.co/datasets/chenhongjin811/NavCWM))
- [x] Upstream Target-Bench Verification Script & Proxy-to-RGB Adapters (`scripts/`, `navcwm/`)
- [ ] Core Code-Space Synthesis Harness, A* Planner & 3DGS VLN Benchmark *(upon acceptance)*

---

## Citation & License

```bibtex
@article{chen2026navcwm,
  author  = {Hongjin Chen and Liangwei Qin and Weicheng Feng and Shaojie Ren and
             Jingwen Sun and Zezhi Liu and Liang Xu and Tonghua Su and
             Chen Gao and Yong Li and Zhibo Chen},
  title   = {{Navigation Code World Model}: Decoupling Semantic Path Planning from Visual Rendering},
  journal = {arXiv preprint arXiv:2611.41729},
  year    = {2026},
  url     = {https://arxiv.org/abs/2611.41729}
}
```

Released under the [Apache License 2.0](LICENSE) (see [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

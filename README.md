<div align="center">

# Navigation Code World Model (NavCWM)

### Decoupling Semantic Path Planning from Visual Rendering

<p>
  <a href="https://arxiv.org/abs/2611.41729"><img src="https://img.shields.io/badge/arXiv-2611.41729-b31b1b?style=for-the-badge&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://chenhongjin811.github.io/NavCWM/"><img src="https://img.shields.io/badge/Project_Page-NavCWM-059669?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="https://huggingface.co/datasets/chenhongjin811/NavCWM"><img src="https://img.shields.io/badge/HF_Dataset-NavCWM-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="Hugging Face Dataset"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge" alt="License: Apache-2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
</p>

</div>

---

## Overview

<p align="center">
  <img src="assets/fig1_teaser.png" alt="NavCWM Teaser Overview" width="100%">
</p>

Navigation video world models built on pixel or latent representations often suffer from metric drift, mode collapse, and weak cross-domain generalization. Rethinking world modeling from robot simulation, **NavCWM** decouples programmatic scene modeling and semantic path planning from visual rendering via executable **Three.js** scene code. From partial egocentric observations, our agent harness synthesizes and verifies code with separate visual and collision layers through closed-loop verification before deterministic planning. The same verified program drives interchangeable rendering back ends without retraining—steering frozen video generators via untextured 3D proxies, or acting as an executable 3DGS spatial memory for real-world navigation.

---

## Decoupled Architecture

<p align="center">
  <img src="assets/fig2_method.png" alt="NavCWM Decoupled Architecture" width="100%">
</p>

- **Code-Space Agent Harness**: Synthesizes and verifies executable Three.js scene programs with explicit visual and collision layers via closed-loop checks.
- **Deterministic Code-Space Planning**: Plans collision-free A* trajectories directly over metric 3D clearance layers.
- **Interchangeable Rendering Back Ends**:
  - *Video Generation*: Untextured 3D geometry proxies steer frozen video generators zero-shot (`MiniMax-H3`, `SolarRenderer`, `EdenLive`).
  - *3D Gaussian Splatting (3DGS)*: Lifts real-world scans once into executable spatial memory with on-demand visual checks for long-horizon navigation.

---

## Highlighted Results

### Target-Bench (All 125 Segments, Official `VGGT-Omega-1B-512`)

> **Protocol Note:** For each segment, NavCWM constructs its 3D scene program and geometry proxy from the causal first-to-current prefix (*I*<sub>1:t</sub>, without future frames, ground-truth trajectories, or ground-truth scale metadata) and guides frozen zero-shot video generators without Target-Bench fine-tuning. All rollouts are evaluated verbatim with unmodified upstream [TUM-AVS/target-bench](https://github.com/TUM-AVS/target-bench) (`evaluation/evaluate.py`, `--gt_trajectory_scope current_to_end`).

| Method | Training-Free | WO ↑ | ADE (m) ↓ | FDE (m) ↓ | MR (%) ↓ | SE ↑ | AC ↑ |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Wan2.2-5B (FT, Reference)<sup>†</sup> | × | 0.478 | 0.400 | 0.915 | 9.0 | 0.393 | 0.834 |
| Sora 2<sup>†</sup> | ✓ | 0.248 | 0.984 | 1.787 | 40.0 | 0.173 | 0.835 |
| Veo 3.1<sup>†</sup> | ✓ | 0.225 | 1.981 | 3.055 | 53.3 | 0.181 | 0.425 |
| Wan2.2-Flash<sup>†</sup> | ✓ | 0.385 | 0.718 | 1.297 | 22.3 | 0.309 | 0.767 |
| MiniMax-H3 (Base, No Proxy) | ✓ | 0.277 | 0.959 | 1.650 | 35.2 | 0.204 | 0.576 |
| SparseVideoNav (NeurIPS 2026) | ✓ | 0.197 | 1.282 | 2.363 | 45.0 | 0.121 | 0.621 |
| ImagiNav (IROS 2026) | ✓ | 0.150 | 1.153 | 2.185 | 51.8 | 0.066 | **0.988** |
| **NavCWM w/ MiniMax-H3 (`seed=42`, Table I)** | ✓ | **0.503** | 0.530 | 0.820 | **11.3** | **0.430** | 0.903 |
| **NavCWM w/ MiniMax-H3 (3-Seed Mean ± Std)** | ✓ | **0.5008 ± 0.0029** | 0.5303 ± 0.0016 | 0.8321 ± 0.0115 | 11.35 ± 0.34 | 0.4267 ± 0.0040 | 0.9023 ± 0.0007 |
| **NavCWM w/ SolarRenderer (`seed=42`)** | ✓ | 0.496 | **0.503** | 0.848 | **11.3** | 0.424 | 0.851 |
| **NavCWM w/ EdenLive (`seed=42`)** | ✓ | 0.494 | 0.559 | **0.818** | 12.2 | 0.424 | 0.849 |

*<sup>†</sup>Reported in Target-Bench. Bold marks the best single-seed zero-shot score in Table I; Wan2.2-5B (FT) is a fine-tuned reference. Multi-seed verification spans `seeds 42 / 123 / 456` (`0.5030 / 0.5019 / 0.4975` WO, sample std `ddof=1`). All 3-seed rollouts, cross-renderer rollouts, and 125 untextured 3D geometry proxies are publicly hosted at [huggingface.co/datasets/chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM).*

<p align="center">
  <img src="assets/fig_baseline_diagnostics.png" alt="Path-length collapse vs. overshoot on Target-Bench" width="58%">
</p>

<p align="center">
  <img src="assets/fig6_ablation.png" alt="Proxy Schedule and Content Ablations" width="100%">
</p>

### 3DGS-to-Code Spatial Memory for Goal Navigation

<p align="center">
  <img src="assets/vln_overview_maps.png" alt="Indoor and Outdoor VLN Trajectory Overviews" width="100%">
</p>

Evaluated on real 3DGS scans (*n* = 100 open-vocabulary queries per scene; identical scans, Gemini 4 backbone, and point-cloud A* search):

| Scene | Method | SR@1m (%) ↑ | SPL (%) ↑ | Tokens ↓ |
|---|---|:---:|:---:|:---:|
| Indoor Lab (16 × 16 m) | ReMEmbR (3DGS Tour) | 77 | 72.5 | 120k |
| Indoor Lab (16 × 16 m) | **NavCWM (Ours)** | **81** | **78.1** | **69k** |
| Outdoor Park (77 × 33 m) | ReMEmbR (3DGS Tour) | 51 | 48.4 | 156k |
| Outdoor Park (77 × 33 m) | **NavCWM (Ours)** | **73** | **68.5** | **48k** |

*SR@1m / SPL: 1 m goal arrival (%); Tokens: mean total LLM tokens per query (excl. one-time lifting).*

For interactive video rollouts, baseline comparisons, cross-renderer transfer, and 3DGS VLN demos, visit the **[Project Page](https://chenhongjin811.github.io/NavCWM/)**.

---

## Reproducing Target-Bench Results & Proxy-to-RGB Inference

### 1. Install Lightweight Package

```bash
pip install -e ".[dev]"
pytest -q
```

### 2. Verify Official Target-Bench Metrics (1 Command)

Download the verified 3-seed and cross-renderer rollouts from [huggingface.co/datasets/chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM), verify SHA-256 checksums, and re-score verbatim with **unmodified upstream** [TUM-AVS/target-bench](https://github.com/TUM-AVS/target-bench):

```bash
bash scripts/verify_target_bench.sh \
  --target-bench-repo /path/to/target-bench \
  --segments-dir /path/to/target-bench/dataset/Benchmark \
  --checkpoint /path/to/vggt_omega_1b_512.pt \
  --renderer minimax_h3   # or: edenlive | solar_renderer | all
```

### 3. Run Proxy-to-RGB Video Inference from the 125 Untextured Proxies

Download `target_bench/proxies/proxies_125.tar` from [huggingface.co/datasets/chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM) and run any frozen renderer adapter (`minimax_h3`, `solar_renderer`, `edenlive`). Note that `navcwm/renderers/` provides lightweight CLI adapters invoking the corresponding upstream renderer repositories and model weights (configured via environment variables such as `NAVCWM_MINIMAX_H3_MODEL_DIR` and `NAVCWM_MINIMAX_H3_REPO_DIR`; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)):

```bash
python scripts/run_proxy_to_rgb.py \
  --renderer minimax_h3 \
  --proxy-mp4 ./NavCWM_Proxies/sample_083_custom_segment_075_377.mp4 \
  --current-frame /path/to/target-bench/dataset/Benchmark/sample_083_custom_segment_075_377/sample_083_custom_segment_075_377_current_frame.png \
  --caption-file /path/to/target-bench/dataset/Benchmark/sample_083_custom_segment_075_377/sample_083_custom_segment_075_377_caption.txt \
  --output-mp4 ./out/sample_083.mp4 \
  --seed 42 --keep-steps 5
```

Add `--dry-run` to inspect the resolved prompt (official Target-Bench caption wrapped in our fixed scene-preservation template) and exact renderer command without GPU execution.

---

## Release Status

- **Live Now (Apache-2.0):**
  - [x] Project Page & Interactive Demos ([chenhongjin811.github.io/NavCWM](https://chenhongjin811.github.io/NavCWM/))
  - [x] Paper ([arXiv:2611.41729](https://arxiv.org/abs/2611.41729))
  - [x] Hugging Face Dataset ([chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM)): 3-seed `MiniMax-H3` rollouts (375 MP4s), cross-renderer `SolarRenderer` & `EdenLive` rollouts (250 MP4s), all 125 untextured 3D geometry proxies, and official `evaluate.py` CSV/JSON summaries
  - [x] 1-command upstream Target-Bench verification (`scripts/verify_target_bench.sh`) and Proxy-to-RGB rendering adapters (`navcwm/renderers/`, `scripts/run_proxy_to_rgb.py`)
- **Upon Acceptance:**
  - [ ] Full `navcwm` Code-Space synthesis harness, NaviStudio Three.js exporter, 5-gate verifier, deterministic A* planner, CPU-only demo, and 3DGS spatial memory benchmark suite

---

## Citation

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

## License

This project is released under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for attribution and upstream model license details.

<div align="center">

# Navigation Code World Model (NavCWM)

### Decoupling Semantic Path Planning from Visual Rendering

<p>
  <a href="https://arxiv.org/abs/2611.41729"><img src="https://img.shields.io/badge/arXiv-2611.41729-b31b1b?style=for-the-badge&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://chenhongjin811.github.io/NavCWM/"><img src="https://img.shields.io/badge/Project_Page-NavCWM-059669?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License: MIT"></a>
</p>

</div>

---

## Overview

<p align="center">
  <img src="assets/fig1_teaser.png" alt="NavCWM Teaser Overview" width="100%">
</p>

Navigation video world models built on pixel or latent representations often suffer mode collapse and weak cross-domain generalization. Rethinking world modeling from robot simulation, **NavCWM** decouples programmatic scene modeling and semantic path planning from visual rendering via executable **Three.js** scene code. From partial egocentric observations, our agent harness synthesizes and verifies code with separate visual and collision layers through closed-loop verification before deterministic planning. The same verified program drives interchangeable rendering back ends without retraining—steering frozen video generators via untextured 3D proxies, or acting as an executable 3DGS spatial memory for real-world navigation. To our knowledge, NavCWM is the first navigation code world model.

---

## Decoupled Architecture

<p align="center">
  <img src="assets/fig2_method.png" alt="NavCWM Decoupled Architecture" width="100%">
</p>

- **Code-Space Agent Harness**: Synthesizes and verifies executable Three.js scene programs with explicit visual and collision layers via closed-loop checks.
- **Deterministic Code-Space Planning**: Plans collision-free A* trajectories directly over metric 3D clearance layers.
- **Interchangeable Rendering Back Ends**:
  - *Video Generation*: Untextured 3D proxies steer frozen video generators zero-shot (`MiniMax-H3`, `SolarRenderer`, `EdenLive`).
  - *3D Gaussian Splatting (3DGS)*: Lifts real-world scans once into executable spatial memory with on-demand visual checks for long-horizon VLN and data generation.

---

## Highlighted Results

### Target-Bench (All 125 Segments)

| Method | Training-Free | WO &uarr; | ADE (m) &darr; | FDE (m) &darr; | MR (%) &darr; | SE &uarr; | AC &uarr; |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Wan2.2-5B (FT, Reference)<sup>&dagger;</sup> | &times; | 0.478 | 0.400 | 0.915 | 9.0 | 0.393 | 0.834 |
| Sora 2<sup>&dagger;</sup> | &check; | 0.248 | 0.984 | 1.787 | 40.0 | 0.173 | 0.835 |
| Veo 3.1<sup>&dagger;</sup> | &check; | 0.225 | 1.981 | 3.055 | 53.3 | 0.181 | 0.425 |
| Wan2.2-Flash<sup>&dagger;</sup> | &check; | 0.385 | 0.718 | 1.297 | 22.3 | 0.309 | 0.767 |
| MiniMax-H3 (Base) | &check; | 0.277 | 0.959 | 1.650 | 35.2 | 0.204 | 0.576 |
| SparseVideoNav (NeurIPS 2026) | &check; | 0.197 | 1.282 | 2.363 | 45.0 | 0.121 | 0.621 |
| ImagiNav (IROS 2026) | &check; | 0.150 | 1.153 | 2.185 | 51.8 | 0.066 | **0.988** |
| **NavCWM w/ MiniMax-H3 (Ours)** | &check; | **0.503** | 0.530 | 0.820 | **11.3** | **0.430** | 0.903 |
| **NavCWM w/ SolarRenderer (Ours)** | &check; | 0.496 | **0.503** | 0.848 | **11.3** | 0.424 | 0.851 |
| **NavCWM w/ EdenLive (Ours)** | &check; | 0.494 | 0.559 | **0.818** | 12.2 | 0.424 | 0.849 |

*<sup>&dagger;</sup>Reported in Target-Bench. Bold marks the best zero-shot score; Wan2.2-5B (FT) is a fine-tuned reference. All three frozen renderers transfer zero-shot within a 0.009 WO spread (`0.494–0.503`) and surpass the fine-tuned reference in WO.*

<p align="center">
  <img src="assets/fig_baseline_diagnostics.png" alt="Path-length collapse vs. overshoot on Target-Bench" width="58%">
</p>

<p align="center">
  <img src="assets/fig6_ablation.png" alt="Proxy Schedule and Content Ablations" width="100%">
</p>

### Executable Spatial Memory for Real-World VLN

<p align="center">
  <img src="assets/vln_overview_maps.png" alt="Indoor and Outdoor VLN Trajectory Overviews" width="100%">
</p>

Evaluated on real 3DGS scans (*n* = 100 open-vocabulary queries per scene; identical scans, Gemini 4 backbone, and point-cloud A* search under 5 s per scene):

| Scene | Method | SR@1m (%) &uarr; | SPL (%) &uarr; | Tokens &darr; |
|---|---|:---:|:---:|:---:|
| Indoor Lab (16 &times; 16 m) | ReMEmbR (3DGS Tour) | 77 | 72.5 | 120k |
| Indoor Lab (16 &times; 16 m) | **NavCWM (Ours)** | **81** | **78.1** | **69k** |
| Outdoor Park (77 &times; 33 m) | ReMEmbR (3DGS Tour) | 51 | 48.4 | 156k |
| Outdoor Park (77 &times; 33 m) | **NavCWM (Ours)** | **73** | **68.5** | **48k** |

*SR@1m / SPL: 1 m goal arrival (%); Tokens: mean total LLM tokens per query (excl. one-time lifting).*

- **Stronger outdoor scaling**: Outdoor 1 m SR jumps **51% &rarr; 73%** (**44% &rarr; 72%** on long routes up to 68.7 m), halving mean endpoint error (**2.14 &rarr; 1.06 m**) while cutting median stop-yaw error below 4&deg; in both scans.
- **Single-turn grounding & efficiency**: **76%** of queries resolve in a single code turn (**1.5 turns / 0.7 on-demand 3DGS views** vs. ReMEmbR **5.8 turns / 5.4 keyframes**), cutting per-scene total tokens **1.7&ndash;3.3&times;** and pooled median latency **2.7&times;** (**35.4 &rarr; 13.3 s**, excl. lifting).

For interactive video rollouts, baseline comparisons, cross-renderer transfer, and VLN demos, visit the **[Project Page](https://chenhongjin811.github.io/NavCWM/)**.

---

## Release Plan

- [x] Project Page & Interactive Demos
- [x] Paper ([arXiv:2611.41729](https://arxiv.org/abs/2611.41729))
- [ ] Core Codebase & Evaluation Scripts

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

This project is released under the [MIT License](LICENSE).

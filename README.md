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

Navigation world models typically couple 3D spatial planning with pixel or latent video generation, causing trajectory drift and brittle out-of-domain transfer. **NavCWM** decouples these roles by lifting partial egocentric observations into an executable **Three.js** scene program refined via render-and-compare, where collision-free paths are planned deterministically in metric code space. The same structural front end drives interchangeable visual rendering backends without fine-tuning—from frozen video generators steered by untextured white-box proxies to executable 3D spatial memory with 3DGS rendering for real-world Vision-Language Navigation (VLN) planning and data generation. To our knowledge, NavCWM is the first code world model for navigation.

---

## Decoupled Architecture

<p align="center">
  <img src="assets/fig2_method.png" alt="NavCWM Decoupled Architecture" width="100%">
</p>

- **Metric Scene Lifting**: Synthesizes and refines executable Three.js scene programs with explicit visual and collision layers.
- **Deterministic Code-Space Planning**: Plans collision-free A* trajectories directly in metric 3D code space.
- **Interchangeable Rendering Backends**:
  - *Generative*: Untextured white-box proxy guidance lifts frozen video world models zero-shot (`MiniMax-H3`, `SolarRenderer`, `EdenLive`).
  - *Reconstructive*: Lifts real-world 3DGS scans once into executable 3D spatial memory for long-horizon VLN planning and instruction-driven data generation.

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

*<sup>&dagger;</sup>Reported in Target-Bench. Bold marks the best training-free score; Wan2.2-5B (FT) is a fine-tuned reference. All three frozen renderers steered by NavCWM surpass both zero-shot baselines and the fine-tuned reference in overall score (WO).*

<p align="center">
  <img src="assets/fig6_ablation.png" alt="Proxy Schedule and Content Ablations" width="100%">
</p>

### Executable Spatial Memory for Real-World VLN

<p align="center">
  <img src="assets/vln_overview_maps.png" alt="Indoor and Outdoor VLN Trajectory Overviews" width="100%">
</p>

Spatial memory evaluation in real 3DGS scans (*n* = 100 tasks per scene; unified raw point-cloud GT & obstacle fields; identical 3DGS inputs and Kimi K3 backbone):

| Scene | Method | NE (m) &darr; | SR@1m (%) &uarr; | SPL (%) &uarr; | PC CF (%) &uarr; | FullSR (%) &uarr; | Toks &darr; |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Indoor Lab (16 &times; 16 m) | ReMEmbR (3DGS Tour) | 2.65 | 47 | 42.8 | **100** | 47 | 65k |
| Indoor Lab (16 &times; 16 m) | **NavCWM (Ours)** | **0.81** | **75** | **71.6** | 85 | **64** | **26k** |
| Outdoor Park (77 &times; 33 m) | ReMEmbR (3DGS Tour) | 5.00 | 11 | 10.6 | **94** | 11 | 46k |
| Outdoor Park (77 &times; 33 m) | **NavCWM (Ours)** | **2.13** | **53** | **48.5** | 75 | **46** | **14k** |

*NE: mean navigation error; SR@1m: strict 1 m arrival; PC CF: raw point-cloud zero-penetration collision-free rate (0.20 m torso clearance: 72% vs. 90% indoor, 66% vs. 85% outdoor); FullSR: joint 1 m arrival & PC CF; Toks: mean prompt tokens per query.*

- **Indoor Lab (16 &times; 16 m, 100 tasks)**: Median NE **0.42 vs. 1.15 m**, 3 m SR **97% vs. 79%**, sensor-measured target surface (&le;1.5 m) **90.6% vs. 59.4%**, shared point-cloud planner safe arrival **75% vs. 47%**, batch A* planning in **2.81 s**.
- **Outdoor Park (77 &times; 33 m, 100 tasks, up to 68.7 m)**: Median NE **0.77 vs. 2.60 m**, 3 m SR **89% vs. 62%**, sensor-measured target surface (&le;1.5 m) **89.9% vs. 56.6%**, long-route 1 m SR **44% vs. 0%**, shared point-cloud planner safe arrival **53% vs. 11%**, batch A* planning in **4.88 s**.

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
  author  = {Hongjin Chen and Liangwei Qin and Shaojie Ren and Weicheng Feng and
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

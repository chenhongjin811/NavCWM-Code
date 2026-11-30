<div align="center">

# Navigation Code World Model (NavCWM)

### Decoupling Semantic Path Planning from Visual Rendering

<p>
  <strong>Hongjin Chen</strong><sup>1,2,*</sup>,
  <strong>Liangwei Qin</strong><sup>1,*</sup>,
  <strong>Weicheng Feng</strong><sup>3,*</sup>,
  <strong>Shaojie Ren</strong><sup>2,4</sup>,
  <strong>Jingwen Sun</strong><sup>2,5</sup>,
  <strong>Zezhi Liu</strong><sup>2,6</sup>,
  <strong>Liang Xu</strong><sup>2</sup>,
  <strong>Tonghua Su</strong><sup>1</sup>,
  <strong>Chen Gao</strong><sup>2,7,&dagger;</sup>,
  <strong>Zhibo Chen</strong><sup>2,5,&dagger;</sup>
</p>

<p>
  <sup>1</sup>Harbin Institute of Technology &nbsp;&middot;&nbsp;
  <sup>2</sup>Zhongguancun Academy &nbsp;&middot;&nbsp;
  <sup>3</sup>Shandong University &nbsp;&middot;&nbsp;
  <sup>4</sup>University of the Chinese Academy of Sciences<br>
  <sup>5</sup>University of Science and Technology of China &nbsp;&middot;&nbsp;
  <sup>6</sup>Nankai University &nbsp;&middot;&nbsp;
  <sup>7</sup>Tsinghua University
</p>

<p>
  <sup>*</sup>Equal contribution &nbsp;&middot;&nbsp; <sup>&dagger;</sup>Corresponding authors
</p>

<p>
  <a href="https://chenhongjin811.github.io/NavCWM-page/"><img src="https://img.shields.io/badge/Project_Page-NavCWM-059669?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License: MIT"></a>
</p>

</div>

---

## Overview

<p align="center">
  <img src="assets/fig1_teaser.png" alt="NavCWM Teaser Overview" width="100%">
</p>

Embodied navigation world models typically couple 3D spatial planning with pixel or latent video generation, causing trajectory drift and brittle generalization. **NavCWM** decouples these roles by lifting partial egocentric observations into an executable **Three.js** scene program refined via render-and-compare, where collision-free paths are planned deterministically in metric code space. The same structural front end drives interchangeable visual rendering backends without fine-tuning—from frozen video generators guided by untextured white-box proxies to reconstructive neural rendering for fast, instruction-driven Vision-Language Navigation (VLN) trajectory synthesis.

---

## Decoupled Architecture

<p align="center">
  <img src="assets/fig2_method.png" alt="NavCWM Decoupled Architecture" width="100%">
</p>

- **Metric Scene Lifting**: Synthesizes and refines executable Three.js scene programs with explicit visual and collision layers.
- **Deterministic Code-Space Planning**: Plans collision-free A* trajectories directly in metric 3D code space.
- **Interchangeable Rendering Backends**:
  - *Generative*: Untextured white-box proxy guidance lifts frozen video world models zero-shot (`MiniMax-H3`, `SolarRenderer`, `EdenLive`).
  - *Reconstructive*: Drives fast, instruction-grounded real-world VLN data generation.

---

## Highlighted Results

### Target-Bench (All 125 Segments, Training-Free)

| Method | Training-Free | WO &uarr; | ADE (m) &darr; | FDE (m) &darr; | MR (%) &darr; | SE &uarr; | AC &uarr; |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| MiniMax-H3 (Base) | &check; | 0.277 | 0.959 | 1.650 | 35.2 | 0.204 | 0.576 |
| **NavCWM w/ MiniMax-H3 (Ours)** | &check; | **0.472** | 0.599 | 1.006 | 13.6 | 0.398 | 0.864 |
| **NavCWM w/ SolarRenderer (Ours)** | &check; | 0.470 | **0.567** | 0.961 | 14.6 | **0.403** | 0.785 |
| **NavCWM w/ EdenLive (Ours)** | &check; | 0.456 | 0.583 | **0.927** | **13.3** | 0.377 | **0.868** |

<p align="center">
  <img src="assets/fig6_ablation.png" alt="Proxy Schedule and Content Ablations" width="100%">
</p>

### Real-World VLN Data Generation (Unseen Indoor & Outdoor Scenes)

<p align="center">
  <img src="assets/vln_overview_maps.png" alt="Indoor and Outdoor VLN Trajectory Overviews" width="100%">
</p>

- **Indoor Lab (16 m &times; 16 m, 100 tasks)**: Batch A* planning in **3.46 s**, **0.40 m** median goal error, **0** code-space collisions.
- **Outdoor Park (77 m &times; 33 m, 100 tasks, up to 68.7 m)**: Batch A* planning in **6.16 s**, **0.18 m** median goal error, **0** code-space collisions.

For interactive video rollouts, baseline comparisons, cross-renderer transfer, and VLN demos, visit the **[Project Page](https://chenhongjin811.github.io/NavCWM-page/)**.

---

## Repository Status

- [x] Interactive Project Page & Visual Assets
- [ ] Executable Three.js Scene Lifting & Render-and-Compare Pipeline
- [ ] White-Box Proxy Rendering & Frozen Video Renderer Guidance
- [ ] Real-World VLN Trajectory Synthesis & Evaluation Suite

---

## Citation

```bibtex
@misc{chen2026navcwm,
  author = {Hongjin Chen and Liangwei Qin and Weicheng Feng and Shaojie Ren and
            Jingwen Sun and Zezhi Liu and Liang Xu and Tonghua Su and
            Chen Gao and Zhibo Chen},
  title  = {{Navigation Code World Model}: Decoupling Semantic Path Planning from Visual Rendering},
  year   = {2026},
  url    = {https://chenhongjin811.github.io/NavCWM-page/}
}
```

## License

This project is released under the [MIT License](LICENSE).

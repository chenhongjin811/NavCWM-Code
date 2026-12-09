# Environment Setup & Reproducibility Guide

NavCWM keeps its core verification package lightweight and delegates evaluation and video rendering to unmodified upstream repositories.

---

## 1. NavCWM Lightweight Package (CPU, Python ≥ 3.10)

```bash
conda create -n navcwm python=3.10 -y
conda activate navcwm
pip install -e ".[dev]"
pytest -q
```

---

## 2. Official Target-Bench Evaluation Setup

To independently reproduce all reported Target-Bench metrics (`VGGT-Omega-1B-512`, `--gt_trajectory_scope current_to_end`, 125/125 segments):

1. **Install upstream `TUM-AVS/target-bench`:**
   ```bash
   git clone https://github.com/TUM-AVS/target-bench.git
   cd target-bench
   bash set_env.sh install
   conda activate target-bench-eval
   pip install huggingface_hub
   ```
2. **Download official Target-Bench benchmark data & `VGGT-Omega-1B-512` checkpoint** following the [Target-Bench README](https://github.com/TUM-AVS/target-bench#data-setup).
3. **Run 1-command verification** from the `NavCWM-Code` root:
   ```bash
   bash scripts/verify_target_bench.sh \
     --target-bench-repo /path/to/target-bench \
     --segments-dir /path/to/target-bench/dataset/Benchmark \
     --checkpoint /path/to/vggt_omega_1b_512.pt \
     --python "$(which python)" \
     --renderer minimax_h3   # or: edenlive | solar_renderer | all
   ```
   Expected output for `minimax_h3` (3 seeds: `42`, `123`, `456`):
   - `run1` (`seed=42`): **WO `0.5030`**, ADE `0.5302 m`, FDE `0.8198 m`, MR `11.28%`, SE `0.4304`, AC `0.9027`
   - `run2` (`seed=123`): **WO `0.5019`**, ADE `0.5288 m`, FDE `0.8341 m`, MR `11.04%`, SE `0.4273`, AC `0.9015`
   - `run3` (`seed=456`): **WO `0.4975`**, ADE `0.5321 m`, FDE `0.8425 m`, MR `11.72%`, SE `0.4224`, AC `0.9027`
   - **3-Seed Mean ± Std (`ddof=1`):** **WO `0.5008 ± 0.0029`**

---

## 3. Proxy-to-RGB Video Rendering Backends

Download the 125 untextured 3D geometry proxies (`target_bench/proxies/proxies_125.tar`) from [huggingface.co/datasets/chenhongjin811/NavCWM](https://huggingface.co/datasets/chenhongjin811/NavCWM) and extract into `./NavCWM_Proxies/`.

### A. MiniMax-H3 (`CodeVideoModel` / `MiniMax-H3-ref2va`)

Our primary MiniMax-H3 runs (`K=5`, `960×544`, 124 frames, 24 fps) use upstream [`code-video-model/CodeVideoModel`](https://github.com/code-video-model/CodeVideoModel) (`cvm.video.generate`) with `MiniMax-H3-ref2va` weights. Reference environment: Python 3.10, PyTorch 2.7 (`cu126`), 2×80 GB GPUs (splitting text encoder and diffusion model across `--text-device` and `--generation-device`).

```bash
export NAVCWM_MINIMAX_H3_MODEL_DIR=/path/to/MiniMax-H3-ref2va
python scripts/run_proxy_to_rgb.py \
  --renderer minimax_h3 \
  --proxy-mp4 ./NavCWM_Proxies/<segment>.mp4 \
  --current-frame /path/to/Benchmark/<segment>/<segment>_current_frame.png \
  --caption-file /path/to/Benchmark/<segment>/<segment>_caption.txt \
  --output-mp4 ./out/<segment>.mp4 \
  --seed 42 --keep-steps 5 \
  --text-device cuda:0 --generation-device cuda:1
```

> **License Note:** Check [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for MiniMax-H3 territorial restrictions. For a globally permissible Apache-2.0 backend, use **EdenLive**.

### B. Cross-Renderer Adapters (`SolarRenderer`, `EdenLive`)

Configure the corresponding upstream repository and checkpoint paths via environment variables:

| Backend | Upstream Repo | Required Environment Variables |
|---|---|---|
| `minimax_h3` | `code-video-model/CodeVideoModel` + `MiniMax-H3-ref2va` | `NAVCWM_MINIMAX_H3_MODEL_DIR` (optional: `NAVCWM_MINIMAX_H3_REPO_DIR`, `NAVCWM_MINIMAX_H3_PYTHON`) |
| `solar_renderer` | `Enderfga/SolarRenderer` | `NAVCWM_SOLAR_REPO_DIR`, `NAVCWM_SOLAR_MODEL_DIR`, `NAVCWM_SOLAR_LORA_PATH`, `NAVCWM_SOLAR_PYTHON` |
| `edenlive` | `VAST-AI-Research/EdenLive` | `NAVCWM_EDENLIVE_REPO_DIR`, `NAVCWM_EDENLIVE_MODEL_DIR`, `NAVCWM_EDENLIVE_PYTHON` |
| `target_bench` | `TUM-AVS/target-bench` | `NAVCWM_TARGET_BENCH_REPO`, `NAVCWM_TARGET_BENCH_PYTHON`, `NAVCWM_VGGT_OMEGA_CHECKPOINT` |

#!/usr/bin/env bash
# Independent verification of NavCWM Target-Bench rollouts using unmodified
# upstream TUM-AVS/target-bench (evaluation/evaluate.py, VGGT-Omega-1B-512).
#
# Example:
#   bash scripts/verify_target_bench.sh \
#     --target-bench-repo /path/to/target-bench \
#     --segments-dir /path/to/target-bench/dataset/Benchmark \
#     --checkpoint /path/to/vggt_omega_1b_512.pt \
#     --renderer minimax_h3
set -euo pipefail

HF_REPO="chenhongjin811/NavCWM"
TARGET_BENCH_REPO=""
SEGMENTS_DIR=""
CHECKPOINT=""
OUT_DIR="./verify_target_bench_out"
RENDERER="minimax_h3" # minimax_h3 | edenlive | solar_renderer | all
PYTHON_BIN="${PYTHON_BIN:-python}"
SKIP_DOWNLOAD=0

usage() {
  cat <<'EOF'
Usage: bash scripts/verify_target_bench.sh [options]

Options:
  --target-bench-repo PATH   Path to unmodified TUM-AVS/target-bench repo (required)
  --segments-dir PATH        Path to Target-Bench Benchmark segments dir (required)
  --checkpoint PATH          Optional local VGGT-Omega-1B-512 checkpoint path
  --hf-repo REPO             Hugging Face dataset repo (default: chenhongjin811/NavCWM)
  --renderer NAME            minimax_h3 | edenlive | solar_renderer | all (default: minimax_h3)
  --out-dir PATH             Working & output directory (default: ./verify_target_bench_out)
  --python BIN               Python executable for target-bench evaluate.py (default: python)
  --skip-download            Reuse already-downloaded archives under --out-dir/hf_cache
  -h, --help                 Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target-bench-repo) TARGET_BENCH_REPO="$2"; shift 2 ;;
    --segments-dir) SEGMENTS_DIR="$2"; shift 2 ;;
    --checkpoint) CHECKPOINT="$2"; shift 2 ;;
    --hf-repo) HF_REPO="$2"; shift 2 ;;
    --renderer) RENDERER="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    --python) PYTHON_BIN="$2"; shift 2 ;;
    --skip-download) SKIP_DOWNLOAD=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ -z "$TARGET_BENCH_REPO" || -z "$SEGMENTS_DIR" ]]; then
  echo "Error: --target-bench-repo and --segments-dir are required." >&2
  usage
  exit 2
fi

EVAL_PY="${TARGET_BENCH_REPO}/evaluation/evaluate.py"
if [[ ! -f "$EVAL_PY" ]]; then
  echo "Error: upstream evaluate.py not found at ${EVAL_PY}" >&2
  exit 1
fi

case "$RENDERER" in
  minimax_h3)     TARS=("target_bench/rollouts/minimax_h3_3seed.tar") ;;
  edenlive)       TARS=("target_bench/rollouts/edenlive_s42.tar") ;;
  solar_renderer) TARS=("target_bench/rollouts/solar_renderer_s42.tar") ;;
  all)            TARS=(
                    "target_bench/rollouts/minimax_h3_3seed.tar"
                    "target_bench/rollouts/edenlive_s42.tar"
                    "target_bench/rollouts/solar_renderer_s42.tar"
                  ) ;;
  *) echo "Error: invalid --renderer '${RENDERER}'" >&2; exit 2 ;;
esac

HF_DIR="${OUT_DIR}/hf_cache"
WM_DIR="${OUT_DIR}/wm_videos"
EVAL_OUT="${OUT_DIR}/eval_out"
mkdir -p "$HF_DIR" "$WM_DIR" "$EVAL_OUT"

# 1. Download SHA256SUMS.txt + requested rollout archives from Hugging Face
if [[ "$SKIP_DOWNLOAD" -eq 0 ]]; then
  if ! "$PYTHON_BIN" -c "import huggingface_hub" >/dev/null 2>&1; then
    echo "Error: huggingface_hub is not installed in ${PYTHON_BIN}. Run: ${PYTHON_BIN} -m pip install huggingface_hub" >&2
    exit 1
  fi
  echo "=== [1/4] Downloading artifacts from Hugging Face (${HF_REPO}) ==="
  "$PYTHON_BIN" - "$HF_REPO" "$HF_DIR" "${TARS[@]}" <<'PY'
import sys
from huggingface_hub import hf_hub_download

repo_id, local_dir, *tars = sys.argv[1:]
for rel in ["SHA256SUMS.txt", *tars]:
    print(f"  downloading {rel} ...", flush=True)
    hf_hub_download(repo_id=repo_id, repo_type="dataset", filename=rel, local_dir=local_dir)
PY
fi

# 2. Verify SHA-256 checksums for downloaded archives
echo "=== [2/4] Verifying SHA-256 checksums ==="
(
  cd "$HF_DIR"
  for rel in "${TARS[@]}"; do
    grep -F "  ${rel}" SHA256SUMS.txt | sha256sum -c -
  done
)

# 3. Extract rollouts and invoke unmodified upstream evaluate.py
echo "=== [3/4] Extracting rollouts & running upstream evaluate.py (VGGT-Omega-1B-512) ==="
CKPT_ARGS=()
if [[ -n "$CHECKPOINT" ]]; then
  CKPT_ARGS=(--checkpoint_path "$CHECKPOINT")
fi

run_eval() {
  local wm_parent="$1"
  local model_name="$2"
  local out_sub="$3"
  mkdir -p "$out_sub"
  "$PYTHON_BIN" "$EVAL_PY" \
    --backbone vggt_omega \
    --segments_dir "$SEGMENTS_DIR" \
    --wm_videos_dir "$wm_parent" \
    --models "$model_name" \
    --output_dir "$out_sub" \
    --gt_trajectory_scope current_to_end \
    --no_plots \
    ${CKPT_ARGS[@]+"${CKPT_ARGS[@]}"}
}

for rel in "${TARS[@]}"; do
  tar -xf "${HF_DIR}/${rel}" -C "$WM_DIR"
done

if [[ "$RENDERER" == "minimax_h3" || "$RENDERER" == "all" ]]; then
  for run in run1 run2 run3; do
    run_eval "${WM_DIR}/NavCWM_MiniMax-H3" "$run" "${EVAL_OUT}/minimax_h3_${run}"
  done
fi
if [[ "$RENDERER" == "edenlive" || "$RENDERER" == "all" ]]; then
  run_eval "$WM_DIR" "NavCWM_EdenLive" "${EVAL_OUT}/edenlive_s42"
fi
if [[ "$RENDERER" == "solar_renderer" || "$RENDERER" == "all" ]]; then
  run_eval "$WM_DIR" "NavCWM_SolarRenderer" "${EVAL_OUT}/solar_renderer_s42"
fi

# 4. Aggregate and print summary table
echo "=== [4/4] Verification Summary ==="
"$PYTHON_BIN" - "$EVAL_OUT" <<'PY'
import csv, math, sys
from pathlib import Path

eval_out = Path(sys.argv[1])

def load_summary(subdir: Path):
    csvs = sorted(subdir.glob("model_summary_*.csv"))
    if not csvs:
        return None
    with open(csvs[-1]) as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return None
    r = rows[0]
    return {
        "n": int(r["num_valid"]),
        "wo": float(r["overall_score_mean"]),
        "ade": float(r["ade_mean"]),
        "fde": float(r["fde_mean"]),
        "mr": float(r["miss_rate_mean"]),
        "se": float(r["se_mean"]),
        "ac": float(r["ac_mean"]),
    }

print(f"{'Run':<24} {'N':>4} {'WO↑':>8} {'ADE↓':>8} {'FDE↓':>8} {'MR%↓':>8} {'SE↑':>8} {'AC↑':>8}")
print("-" * 78)

h3_runs = []
for name in ["minimax_h3_run1", "minimax_h3_run2", "minimax_h3_run3", "solar_renderer_s42", "edenlive_s42"]:
    res = load_summary(eval_out / name)
    if res is None:
        continue
    print(f"{name:<24} {res['n']:>4d} {res['wo']:>8.4f} {res['ade']:>8.4f} {res['fde']:>8.4f} {res['mr']:>8.2f} {res['se']:>8.4f} {res['ac']:>8.4f}")
    if name.startswith("minimax_h3_run"):
        h3_runs.append(res)

if len(h3_runs) == 3:
    print("-" * 78)
    stats = {}
    for k in ("wo", "ade", "fde", "mr", "se", "ac"):
        vals = [r[k] for r in h3_runs]
        m = sum(vals) / 3.0
        s = math.sqrt(sum((v - m) ** 2 for v in vals) / 2.0)
        stats[k] = (m, s)
    print(
        f"{'MiniMax-H3 3-Seed':<24} {'125':>4} "
        f"{stats['wo'][0]:.4f}±{stats['wo'][1]:.4f}  "
        f"ADE={stats['ade'][0]:.4f}±{stats['ade'][1]:.4f}  "
        f"FDE={stats['fde'][0]:.4f}±{stats['fde'][1]:.4f}  "
        f"MR={stats['mr'][0]:.2f}±{stats['mr'][1]:.2f}%"
    )
PY

#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---fast}"
case "$MODE" in
  --forecast|--history-signal|--error-recovery|--item-recovery|--error-ranking|--live-pair|--pair-fit|--pair-visibility|--relative-speed)
  : "${SLIMSTAMPEN_DATA_DIR:?Set SLIMSTAMPEN_DATA_DIR to the directory containing 2017.rda and 2018.rda}"
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
  if [[ "$MODE" == "--relative-speed" ]]; then
    python3 -B "$ROOT/code/experiments/test_relative_speed.py"
    python3 -B "$ROOT/code/experiments/relative_speed.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  if [[ "$MODE" == "--pair-visibility" ]]; then
    python3 -B "$ROOT/code/experiments/test_pair_visibility.py"
    python3 -B "$ROOT/code/experiments/pair_visibility.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    python3 -B "$ROOT/code/experiments/pair_sensitivity.py"
    exit 0
  fi
  if [[ "$MODE" == "--pair-fit" ]]; then
    python3 -B "$ROOT/code/experiments/test_pair_fit.py"
    python3 -B "$ROOT/code/experiments/pair_fit.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    python3 -B "$ROOT/code/experiments/pair_turnover.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  if [[ "$MODE" == "--live-pair" ]]; then
    python3 -B "$ROOT/code/experiments/test_live_pair.py"
    python3 -B "$ROOT/code/experiments/live_pair.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  if [[ "$MODE" == "--error-ranking" ]]; then
    python3 -B "$ROOT/code/experiments/test_error_ranking.py"
    python3 -B "$ROOT/code/experiments/error_ranking.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  if [[ "$MODE" == "--item-recovery" ]]; then
    python3 -B "$ROOT/code/experiments/test_item_recovery.py"
    python3 -B "$ROOT/code/experiments/item_recovery.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  if [[ "$MODE" == "--error-recovery" ]]; then
    python3 -B "$ROOT/code/experiments/test_error_recovery.py"
    for script in error_recovery error_forecast; do
      python3 -B "$ROOT/code/experiments/$script.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    done
    exit 0
  fi
  if [[ "$MODE" == "--history-signal" ]]; then
    python3 -B "$ROOT/code/experiments/test_history_signal.py"
    python3 -B "$ROOT/code/experiments/history_signal.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR"
    exit 0
  fi
  python3 -B "$ROOT/code/experiments/test_cross_year_forecast.py"
  python3 -B "$ROOT/code/experiments/cross_year_forecast.py" --rda-dir "$SLIMSTAMPEN_DATA_DIR" --all-variants
  exit 0
  ;;
esac

echo "=== 小样AI研究组 · 一键可复现验证 ($MODE) ==="

echo "[1/4] 运行非循环神经认知仿真器单元测试 (neuro_sim)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/neuro_sim/test_neuro_sim.py"
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/neuro_sim/test_vib_schema_discovery.py"

echo "[2/4] 运行神经认知动力学理论组 9 套离线独立数值验算..."
for f in verify_cls_stc.py verify_reconsolidation.py verify_unified_pser_cmtf_asp.py verify_stability_plasticity.py verify_flat_branch_nmph.py verify_v3_master_theory.py verify_flat_facts_sensitivity.py verify_highdim_coupled_v4.py verify_mnar_subspace_rescue_v5.py; do
  echo "  -> $f"
  (cd "$ROOT/code/theory" && python3 "$f")
done

MAIMEMO_TSV="/tmp/xiaoyang_datasets/maimemo_dv/extracted/opensource_dataset_difficulty.tsv"
if [[ -f "$MAIMEMO_TSV" ]]; then
  echo "  -> verify_real_lexicon_coupled_v6.py (external MaiMemo TSV found)"
  (cd "$ROOT/code/theory" && python3 verify_real_lexicon_coupled_v6.py)
else
  echo "  -> [SKIPPED] verify_real_lexicon_coupled_v6.py requires external MaiMemo TSV at $MAIMEMO_TSV (download from Harvard Dataverse doi:10.7910/DVN/VAGUL0)."
fi

echo "[3/4] 运行跨学科探索 5 套数值自证脚本及 365 天仿真..."
for f in verify_flat_facts_wild.py verify_stability_plasticity_wild.py verify_ecology_stress_vib_wild.py verify_goodhart_antigaming_wild.py verify_coadaptive_multimodal_wild.py; do
  echo "  -> $f"
  (cd "$ROOT/code/wild_brain" && python3 "$f")
done
echo "  -> run_frontier_c1_c4_365d.py"
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_frontier_c1_c4_365d.py"

if [[ "$MODE" == "--full" ]]; then
  echo "[4/4] 完整模式：重跑 M=15 四环境 Sprint-3 终极对比实验 (~120s)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_experiments_v3.py"
else
  echo "[4/4] 快速模式跳过 M=15 耗时重跑（如需重跑请加 --full 参数）。"
fi

echo "=== ALL REPRODUCIBILITY CHECKS PASSED (EXIT 0) ==="

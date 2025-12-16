#!/bin/bash

# Evaluation requires Docker access (user must be in `docker` group)
DATASET_NAME="/data0/tyh/workspace/Code-Opt/data/datasets/SWE-Perf__efficiency__fs-oracle"
PREDICTIONS_PATH="/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle_repair.jsonl"
RUN_ID="baseline_deepseek_v2_lite"

uv run /data0/tyh/workspace/Code-Opt/swe-perf/evaluation/run_evaluation.py \
  --dataset_name "$DATASET_NAME" \
  --split test \
  --predictions_path "$PREDICTIONS_PATH" \
  --run_id "$RUN_ID" \
  --max_workers 2 \
  --timeout 1800

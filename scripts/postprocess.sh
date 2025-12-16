#!/bin/bash

# Paths
OUTPUT_PATH="/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle.jsonl"
DATASET_PATH="/data0/tyh/workspace/Code-Opt/data/datasets/SWE-Perf__efficiency__fs-oracle"

# Run transfer repair to convert model outputs to unified diffs
cd /data0/tyh/workspace/Code-Opt/swe-perf/generation/oracle && \
uv run -m transfer_repair.transfer_repair \
  --model_output_path "$OUTPUT_PATH" \
  --dataset_path "$DATASET_PATH"

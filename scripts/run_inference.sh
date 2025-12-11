#!/bin/bash

# Configuration
MODEL_PATH="/data1/model/deepseek/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct"
DATASET_PATH="/data0/tyh/workspace/Code-Opt/data/datasets/SWE-Perf__efficiency__fs-oracle"
OUTPUT_PATH="/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle.jsonl"
TENSOR_PARALLEL_SIZE=1

# Run inference
/data0/tyh/workspace/Code-Opt/.venv/bin/python /data0/tyh/workspace/Code-Opt/swe-perf/generation/oracle/run_inference.py \
    --model_path "$MODEL_PATH" \
    --dataset_path "$DATASET_PATH" \
    --output_path "$OUTPUT_PATH" \
    --tensor_parallel_size "$TENSOR_PARALLEL_SIZE"

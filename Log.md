# Development Log

## Environment Configuration
- **Tool**: Switched to `uv` for environment management.
- **Setup**:
  - Initialized virtual environment: `uv venv` (at `/data0/tyh/workspace/Code-Opt/.venv`).
  - Installed dependencies: `vllm`, `datasets`, `jsonlines` via `uv pip install`.
- **Hardware**: Verified `nvidia-smi` (GPUs available).

## Generate Dataset
- Follow the [SWE-Perf Oracle Inference Guide](/swe-perf/generation/oracle/README.md) to generate dataset in *oracle* setting
- Ran `make_datasets.create_text_dataset.py` to generate dataset in `/data0/tyh/workspace/Code-Opt/data/datasets/`:
```bash
cd swe-perf/generation/oracle/

conda run -n sweperf python -m make_datasets.create_text_dataset --dataset_name_or_path SWE-Perf/SWE-Perf --output_dir /data0/tyh/workspace/Code-Opt/data/datasets/ --prompt_style efficiency --file_source oracle --split test
```

## Dataset Inspection
- Ran `inspect_dataset.py` to verify the generated Oracle prompts.
- Output confirms `test` split exists with columns: `['instance_id', 'text', 'repo', 'base_commit', 'problem_statement', 'hints_text', 'created_at', 'patch', 'test_patch', 'file_contents']`.
- First prompt preview:
  ```
  You will be provided with a partial code base and objective functions. You need to improve the objective function's efficiency and execution speed by editing the code base.
  <problem_statement>
  Please enhance the computational efficiency and execution speed across the entire repository. The optimization efforts may target one or more objective functions, including but not limited to:
  {'astropy/utils/diff.py': ['report_diff_values']}
  The following conditions apply:
  1. Acceleration of at least one ...
  ```

## Current Task
- Preparing to run baseline inference using DeepSeek-Coder-V2-Lite-Instruct.
- Created `generation/oracle/run_inference.py` script.
- Creating shell script `scripts/run_inference.sh` to execute the inference.

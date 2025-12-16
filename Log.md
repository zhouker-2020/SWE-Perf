# Development Log

## Environment Configuration [(2025-12-16)-0189530]
- **Tool**: Switched to `uv` for environment management.
- **Setup**:
  - Environment setting:
    - Initialized virtual environment: `uv venv` (at `/data0/tyh/workspace/Code-Opt/.venv`).
    - Installed dependencies: `vllm`, `datasets`, `jsonlines` via `uv pip install`.
  - Project structure:
    - Initialized Git repository; added `swe-perf` via `git subtree`.
    - Created `pyproject.toml` and `.gitignore`.
- **Hardware**: Verified `nvidia-smi` (GPUs available).

## Generate Dataset [(2025-12-16)-0189530]
- Follow the [SWE-Perf Oracle Inference Guide](/swe-perf/generation/oracle/README.md) to generate dataset in *oracle* setting
- Ran `make_datasets.create_text_dataset.py` to generate dataset in `/data0/tyh/workspace/Code-Opt/data/datasets/`:
```bash
cd swe-perf/generation/oracle/

conda run -n sweperf python -m make_datasets.create_text_dataset --dataset_name_or_path SWE-Perf/SWE-Perf --output_dir /data0/tyh/workspace/Code-Opt/data/datasets/ --prompt_style efficiency --file_source oracle --split test
```

## Dataset Inspection [(2025-12-16)-0189530]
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

## Write `run_inference.py` script [(2025-12-16)-0189530]
- Preparing to run baseline inference using DeepSeek-Coder-V2-Lite-Instruct.
- Created `generation/oracle/run_inference.py` script.
- Creating shell script `scripts/run_inference.sh` to execute the inference.

## Baseline Inference [(2025-12-16)-0189530]
- Enhanced `swe-perf/generation/oracle/run_inference.py` with context-aware prompt recomposition: if `dataset['text']` is too long, rebuild prompt using `problem_statement` plus code blocks added by token budget.
- Added `--recompose_prompt` flag; executed `scripts/run_inference.sh` to produce `deepseek_v2_lite_oracle.jsonl`.
- Executed `bash scripts/run_inference.sh` with `--recompose_prompt` enabled to fit model context.
- Output saved to `/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle.jsonl`.
- Post-processed with `uv run -m transfer_repair.transfer_repair` to produce unified diffs:
  - Output directory: `/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle_repair/`
  - Consolidated file: `/data0/tyh/workspace/Code-Opt/data/outputs/deepseek_v2_lite_oracle_repair.jsonl`

## Evaluation Notes [(2025-12-16)-0189530]
- Prepared evaluation command: `bash scripts/evaluate.sh`.
- Docker client detected (`docker --version` OK), but current user lacks permission to access Docker socket within virtualenv (`PermissionError: [Errno 13] Permission denied`).
- Action required: add the current user to the `docker` group or run with appropriate privileges, then re-run evaluation.

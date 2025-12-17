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

## SWE-Perf Evaluation Alignment [(2025-12-17)-f4ace8c]
- Identified a gap between our local vLLM-based baseline (directly running `swe-perf/generation/oracle/run_inference.py`) and the official SWE-Perf evaluation workflow, which uses API-based generation via `swe-perf/generation/oracle/run_api.py:441-516` and downstream Docker evaluation (`swe-perf/evaluation/run_evaluation.py`, `swe-perf/evaluation/check_evaluation.py`).
- Updated `Plan.md` Phase 1 to add an explicit task before local baseline for reproducing the official SWE-Perf evaluation pipeline using `run_api`, ensuring our experiments are comparable to the original benchmark setup.
- Design decision: treat the local vLLM baseline as an auxiliary experiment for exploring repo-level optimization under our own infrastructure, while the `run_api` + `run_evaluation` pipeline serves as the primary reference baseline for SWE-Perf reproduction.

## DeepSeek API Integration [(2025-12-17)-f4ace8c]
- Extended `swe-perf/generation/oracle/run_api.py` to support DeepSeek models alongside the existing OpenAI (`gpt-*`) and Anthropic (`claude-*`) paths.
- Updated `openai_inference(...)` so that when `model_name_or_path.lower()` contains `"deepseek"`, it reads `DEEPSEEK_API_KEY` from the environment, points the OpenAI Python client at `https://api.deepseek.com`, and reuses the existing `call_chat(...)` retry/cost-tracking logic.
- Kept the resume-friendly JSONL writing path unified: DeepSeek predictions now go through the same loop as GPT models, producing `instance_id`, `model_name_or_path`, `full_output`, and `model_patch` via `extract_diff(...)`.
- Made cost computation robust to unknown model pricing by allowing `calc_cost(...)` to fall back to `0.0` when a model name is missing from the `MODEL_COST_PER_INPUT`/`MODEL_COST_PER_OUTPUT` tables, avoiding crashes for new or provider-specific identifiers such as DeepSeek.
- Added `deepseek-chat` to `MODEL_LIMITS`, `MODEL_COST_PER_INPUT`, and `MODEL_COST_PER_OUTPUT`, and updated `openai_inference(...)` so that when filtering by context length for DeepSeek it uses the `tiktoken` encoding `cl100k_base`, matching the OpenAI-compatible token counting behavior used in many DeepSeek API client examples.

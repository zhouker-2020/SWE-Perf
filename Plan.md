# Research Plan: Repo-Level Code Optimization with LLMs

## 1. Project Overview
This project aims to research and develop a standardized workflow for **Repo-Level Code Optimization** using Large Language Models (LLMs). The core methodology is based on a **Profiling-Optimization-Validation (POV)** cycle.

## 2. Core Workflow: Profiling-Optimization-Validation (POV)

We propose a closed-loop workflow to automate performance improvement:

### 2.1. Profiling (Identify)
*   **Goal**: Locate performance bottlenecks in the codebase.
*   **Methods**:
    *   **Dynamic Analysis**: Using profilers (e.g., `cProfile`, `py-spy` for Python) to identify hot paths and slow functions.
    *   **Static Analysis**: analyzing code complexity or anti-patterns (though less effective for runtime performance).
    *   **Test-Driven**: Leveraging existing performance regression tests (as seen in SWE-Perf) to target specific scenarios.
*   **Output**: A list of target functions or modules and their baseline performance metrics.

### 2.2. Optimization (Improve)
*   **Goal**: Generate code patches that improve performance while maintaining correctness.
*   **Strategy**:
    *   **Context Retrieval**: Fetching relevant code dependencies (callees, callers, shared data structures) to support "architectural reasoning".
    *   **LLM Prompting**: Instructing the LLM to apply optimization techniques (e.g., algorithmic changes, caching, concurrency, vectorization).
    *   **Iterative Refinement**: Allowing the LLM to critique and improve its own generated code.
*   **Input**: Target code, context, and profiling data.
*   **Output**: Candidate patches.

### 2.3. Validation (Verify)
*   **Goal**: Ensure the patch is both faster and correct.
*   **Correctness Check**: Running existing unit tests to prevent regression (functional correctness).
*   **Performance Check**: Benchmarking the patched code against the baseline to quantify speedup (e.g., speedup ratio).
*   **Criteria**:
    1.  Passes all tests.
    2.  Speedup > Threshold (e.g., 1.05x).

## 3. Benchmark Research: SWE-Perf

**SWE-Perf** will serve as our primary testbed and reference point. [See Detailed Summary](SWE-Perf-summary.md)

*   **Description**: The first benchmark for evaluating LLMs on repository-level performance optimization.
*   **Composition**: 140 instances from real-world GitHub PRs (9 Python repositories).
*   **Structure**:
    *   **Input**: Full codebase, target functions, performance tests.
    *   **Ground Truth**: Human expert solutions.
    *   **Metric**: Runtime gain vs. Expert gain.
*   **Relevance**: It directly aligns with our repo-level focus and provides a standardized way to measure "Optimization" and "Validation".

## 4. Roadmap

### Phase 0: Preparation (Completed)
*   [x] Analyze SWE-Perf paper and repository in depth.
*   [x] Set up the evaluation environment (Conda/uv).
*   [x] Initialize Project Structure:
    *   [x] Git repository initialization.
    *   [x] Add `swe-perf` as a git subtree.
    *   [x] Configure `pyproject.toml` and `.gitignore`.

### Phase 1: Environment & Baseline (Current)
*   [ ] Reproduce the official SWE-Perf evaluation pipeline using `run_api` and Docker-based evaluation.
    *   Use `swe-perf/generation/oracle/run_api.py` to generate predictions in the official JSONL format (`instance_id`, `model_name_or_path`, `model_patch`).
    *   Evaluate predictions with `swe-perf/evaluation/run_evaluation.py` and `swe-perf/evaluation/check_evaluation.py`.
    *   Compare metrics between the official `run_api` baseline and our local vLLM-based baseline to quantify any gaps.
*   [ ] Run a local baseline LLM on a subset of SWE-Perf to understand current limitations.
    *   **Selected Models**:
        - `/data1/model/deepseek/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct`

### Phase 2: Implementing the POV Agent
*   [ ] **Profiling Module**: Implement a tool to automatically run tests and capture profiles.
*   [ ] **Optimization Module**: Develop a prompt strategy that incorporates profiling data and repository context.
*   [ ] **Validation Module**: Build a harness to execute tests and compare execution times.

### Phase 3: Advanced Research
*   [ ] Investigate **Architectural Reasoning**: How to enable LLMs to refactor cross-file structures for performance (a key gap identified by SWE-Perf).
*   [ ] Explore **RAG for Optimization**: Retrieving similar optimization patterns from a knowledge base.

## 5. Interaction Protocol
*   All code and documentation will be in **English**.
*   We will strictly follow this `Plan.md`.
*   Updates to the plan will be made as we progress.

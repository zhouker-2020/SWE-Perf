import argparse
import json
import os
from typing import Dict, List, Tuple

from datasets import load_from_disk
from vllm import LLM, SamplingParams
from make_datasets.utils import extract_diff


def count_tokens(text: str, tokenizer) -> int:
    """Return the number of tokens in a string using the provided tokenizer."""
    return len(tokenizer.encode(text))


def build_truncated_prompt(problem_statement: str, file_contents: Dict[str, str], tokenizer, max_tokens: int, safety_margin: int = 2048) -> str:
    """Build a prompt that respects the model's max context length by including the problem statement and a subset of repository files.

    Files are added in ascending order of token count until the token budget is reached. Each file is wrapped as a Python code block to preserve structure for downstream post-processing.
    """
    header = (
        "You will be provided with a partial code base and objective functions. "
        "You need to improve the objective function's efficiency and execution speed by editing the code base.\n"
    )
    prompt = header + "<problem_statement>\n" + problem_statement.strip() + "\n</problem_statement>\n\n"

    budget = max(0, max_tokens - safety_margin)
    current = count_tokens(prompt, tokenizer)

    items: List[Tuple[str, str, int]] = []
    for path, content in file_contents.items():
        tok = count_tokens(content, tokenizer)
        items.append((path, content, tok))
    items.sort(key=lambda x: x[2])

    added_files: List[str] = []
    for path, content, tok in items:
        block = f"# {path}\n```python\n{content}\n```\n\n"
        block_tokens = count_tokens(block, tokenizer)
        if current + block_tokens > budget:
            break
        prompt += block
        current += block_tokens
        added_files.append(path)

    if not added_files:
        # If nothing fits, include the smallest file anyway by truncating its content.
        smallest = min(items, key=lambda x: x[2]) if items else None
        if smallest:
            path, content, _ = smallest
            # Take a prefix of the file until budget is met
            content_tokens = tokenizer.encode(content)
            max_take = max(0, budget - current)
            truncated = tokenizer.decode(content_tokens[:max_take]) if max_take > 0 else ""
            prompt += f"# {path}\n```python\n{truncated}\n```\n\n"

    return prompt


def main():
    """Run baseline inference with vLLM, enforcing prompt length within the model's context window."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, required=True, help="Path to the model")
    parser.add_argument("--dataset_path", type=str, required=True, help="Path to the dataset")
    parser.add_argument("--output_path", type=str, required=True, help="Path to save the output jsonl")
    parser.add_argument("--tensor_parallel_size", type=int, default=1, help="Number of GPUs to use")
    parser.add_argument("--recompose_prompt", action="store_true", help="Recompose prompts from dataset fields to fit context")
    args = parser.parse_args()

    print(f"Loading dataset from {args.dataset_path}...")
    dataset = load_from_disk(args.dataset_path)
    if "test" in dataset:
        dataset = dataset["test"]
    print(f"Loaded {len(dataset)} examples.")

    print(f"Initializing model from {args.model_path}...")
    llm = LLM(model=args.model_path, tensor_parallel_size=args.tensor_parallel_size, trust_remote_code=True)
    tokenizer = llm.get_tokenizer()

    # Derive max model length from the engine config when available
    try:
        max_model_len = int(llm.llm_engine.model_config.max_model_len)
    except Exception:
        max_model_len = 131072  # Fallback if not available

    sampling_params = SamplingParams(temperature=0.0, max_tokens=1024)

    instance_ids = dataset["instance_id"]
    if args.recompose_prompt:
        prompts: List[str] = []
        for i in range(len(dataset)):
            problem_statement = dataset[i]["problem_statement"]
            file_contents = json.loads(dataset[i]["file_contents"]) if isinstance(dataset[i]["file_contents"], str) else dataset[i]["file_contents"]
            prompt = build_truncated_prompt(problem_statement, file_contents, tokenizer, max_model_len)
            prompts.append(prompt)
    else:
        prompts = dataset["text"]
        # If any prompt is too long, rebuild it from fields to fit.
        recomposed = []
        for i, p in enumerate(prompts):
            if count_tokens(p, tokenizer) > max_model_len:
                problem_statement = dataset[i]["problem_statement"]
                file_contents = json.loads(dataset[i]["file_contents"]) if isinstance(dataset[i]["file_contents"], str) else dataset[i]["file_contents"]
                rp = build_truncated_prompt(problem_statement, file_contents, tokenizer, max_model_len)
                recomposed.append(rp)
            else:
                recomposed.append(p)
        prompts = recomposed

    model_name_or_path = args.model_path

    print("Generating...")
    outputs = llm.generate(prompts, sampling_params)

    print(f"Saving results to {args.output_path}...")
    os.makedirs(os.path.dirname(args.output_path), exist_ok=True)
    with open(args.output_path, "w") as f:
        for instance_id, output in zip(instance_ids, outputs):
            generated_text = output.outputs[0].text
            model_patch = extract_diff(generated_text)
            result = {
                "instance_id": instance_id,
                "model_name_or_path": model_name_or_path,
                "full_output": generated_text,
                "model_patch": model_patch,
            }
            f.write(json.dumps(result) + "\n")

    print("Done.")


if __name__ == "__main__":
    main()

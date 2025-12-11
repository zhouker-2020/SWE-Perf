import argparse
import json
import os
from datasets import load_from_disk
from vllm import LLM, SamplingParams
from tqdm import tqdm

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, required=True, help="Path to the model")
    parser.add_argument("--dataset_path", type=str, required=True, help="Path to the dataset")
    parser.add_argument("--output_path", type=str, required=True, help="Path to save the output jsonl")
    parser.add_argument("--tensor_parallel_size", type=int, default=1, help="Number of GPUs to use")
    args = parser.parse_args()

    # Load dataset
    print(f"Loading dataset from {args.dataset_path}...")
    dataset = load_from_disk(args.dataset_path)
    if "test" in dataset:
        dataset = dataset["test"]
    
    print(f"Loaded {len(dataset)} examples.")

    # Initialize vLLM
    print(f"Initializing model from {args.model_path}...")
    llm = LLM(model=args.model_path, tensor_parallel_size=args.tensor_parallel_size, trust_remote_code=True)
    
    # Sampling parameters
    sampling_params = SamplingParams(temperature=0.0, max_tokens=4096)

    # Prepare inputs
    prompts = dataset["text"]
    instance_ids = dataset["instance_id"]

    # Generate
    print("Generating...")
    outputs = llm.generate(prompts, sampling_params)

    # Save results
    print(f"Saving results to {args.output_path}...")
    os.makedirs(os.path.dirname(args.output_path), exist_ok=True)
    
    with open(args.output_path, "w") as f:
        for instance_id, output in zip(instance_ids, outputs):
            generated_text = output.outputs[0].text
            result = {
                "instance_id": instance_id,
                "full_output": generated_text
            }
            f.write(json.dumps(result) + "\n")

    print("Done.")

if __name__ == "__main__":
    main()

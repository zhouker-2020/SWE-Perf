from datasets import load_from_disk

ds_path = "/data0/tyh/workspace/Code-Opt/data/datasets/SWE-Perf__efficiency__fs-oracle"
ds = load_from_disk(ds_path)
print(f"Columns: {ds.column_names}")
print(f"First instance example:\n{ds['test'][0].keys()}")
print(f"First prompt:\n{ds['test'][0]['text'][:500]}...") # Print first 500 chars of prompt

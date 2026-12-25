"""Summarize actual live attempts. Optional prices are USD per million tokens."""

import argparse, json, os
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--input-price", type=float)
parser.add_argument("--output-price", type=float)
opts = parser.parse_args()
tasks = json.loads(
    (Path(os.getenv("RESULTS", "benchmarks/results")) / "live.json").read_text()
)
for title, attempts in [
    ("Single shot", [x["attempts"][:1] for x in tasks]),
    ("With repair", [x["attempts"] for x in tasks]),
]:
    all_calls = [a for task in attempts for a in task]
    passed = sum(
        "total" in a[-1] and a[-1]["passed"] == a[-1]["total"] for a in attempts
    )
    print(
        title,
        passed,
        "of",
        len(tasks),
        "designs passed",
        len(all_calls),
        "calls",
        len(all_calls) - len(tasks),
        "retries",
    )
    print("Failed API or tool requests", sum("error" in a for a in all_calls))
    print(
        "Recorded time including failed attempts (ms)",
        sum(a.get("elapsed_ms", 0) for a in all_calls),
    )
    usage = [a.get("usage") or {} for a in all_calls]
    if all("prompt_tokens" in u and "completion_tokens" in u for u in usage):
        prompt = sum(u["prompt_tokens"] for u in usage)
        completion = sum(u["completion_tokens"] for u in usage)
        print("Input and output tokens", prompt, completion)
        if opts.input_price is not None and opts.output_price is not None:
            print(
                "Estimated USD",
                (prompt * opts.input_price + completion * opts.output_price) / 1e6,
            )
    else:
        print("Incomplete usage. Check the provider billing page.")

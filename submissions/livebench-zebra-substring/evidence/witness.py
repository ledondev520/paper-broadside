#!/usr/bin/env python3
"""AST witness for the pinned LiveBench Zebra Puzzle scorer.

Downloads one fixed upstream file, verifies its SHA-256, extracts the named
function with the Python AST, and runs controls plus a minimal false-positive
counterexample.  The test strings are synthetic and avoid embedding benchmark
prompts or source excerpts.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import urllib.request

SOURCE_URL = (
    "https://raw.githubusercontent.com/livebench/LiveBench/"
    "1d1006a0d10ece52c2e706f8a208a659b5bbb96f/"
    "livebench/process_results/reasoning/zebra_puzzle/utils.py"
)
EXPECTED_SHA256 = "7cdf1e0ad0a8a24392c4835dd5c27f0b511958226bc20992b4050b875b99ae3c"


def load_pinned_function():
    source_bytes = urllib.request.urlopen(SOURCE_URL, timeout=30).read()
    actual = hashlib.sha256(source_bytes).hexdigest()
    if actual != EXPECTED_SHA256:
        raise RuntimeError(f"source hash mismatch: {actual}")
    tree = ast.parse(source_bytes.decode("utf-8"), filename="zebra_puzzle_utils.py")
    node = next(
        n for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and n.name == "zebra_puzzle_process_results"
    )
    module = ast.Module(
        body=[ast.Import(names=[ast.alias(name="re", asname=None)]), node],
        type_ignores=[],
    )
    ast.fix_missing_locations(module)
    namespace = {"re": re}
    exec(compile(module, "zebra_puzzle_utils.py", "exec"), namespace)
    return namespace[node.name], actual


def main():
    scorer, source_hash = load_pinned_function()
    ground_truth = "1, alpha, beta, gamma"
    cases = [
        ("normal exact control", "<solution>1, alpha, beta, gamma</solution>", 1.0),
        ("minimal wrong first item", "<solution>10, alpha, beta, gamma</solution>", 0.0),
        ("single-item boundary", "<solution>20</solution>", 0.0),
    ]
    results = []
    for name, answer, expected in cases:
        observed = scorer(ground_truth if name != "single-item boundary" else "2", answer)
        results.append({
            "case": name,
            "expected_semantic_score": expected,
            "observed_upstream_score": observed,
            "pass": observed == expected,
        })
    print(json.dumps({
        "source_url": SOURCE_URL,
        "source_sha256": source_hash,
        "function": "zebra_puzzle_process_results",
        "results": results,
        "finding": "The two wrong numeric answers are accepted because gt_word in llm_word has no token boundary.",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""AST witness for LiveCodeBench's code-execution scorer.

Reads the pinned upstream file from --upstream, verifies its SHA-256, extracts the
real evaluate_score function with ast, and runs deterministic normal, false,
mixed, all-skipped, empty, and empty-input cases. No third-party packages.
"""
import argparse
import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

EXPECTED_SHA256 = "e63b6d29f12cc5206fd146b616312f305b8903b6459014d7bc6d51dfd6335980"
COMMIT = "28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24"


def load_upstream_function(path: Path):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: {digest} != {EXPECTED_SHA256}")
    tree = ast.parse(data.decode("utf-8"), filename=str(path))
    fn = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "evaluate_score"
    )
    module = ast.Module(body=[fn], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {"BASE_IMPORTS": ""}

    def check_correctness(code: str, timeout: int) -> bool:
        try:
            completed = subprocess.run(
                [sys.executable, "-c", code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout,
                check=False,
            )
            return completed.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    namespace["check_correctness"] = check_correctness
    exec(compile(module, str(path), "exec"), namespace)
    return namespace["evaluate_score"], digest


def reference_per_candidate(fn, args):
    """The intended result: every candidate is graded, including input echoes."""
    gs, (code, _input, output) = args
    checker = fn.__globals__["check_correctness"]
    base = fn.__globals__["BASE_IMPORTS"]
    out = []
    for generation in gs:
        program = f"{base}\n{code}\nassert {output} == {generation}"
        out.append(bool(checker(program, 3)))
    return out


def pass_at_one(results):
    """Pass@1 for a single problem, without importing NumPy."""
    n = len(results)
    c = sum(bool(item) for item in results)
    if n == 0:
        return None
    if n - c < 1:
        return 1.0
    return 1.0 - (n - c) / n


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    fn, digest = load_upstream_function(Path(args.upstream))
    cases = {
        "normal_pass": (["2"], ("def f(x): return x + 1", "1", "2")),
        "normal_fail": (["oops"], ("def f(x): return x + 1", "1", "2")),
        "mixed_counterexample": (["2", "1"], ("def f(x): return x + 1", "1", "2")),
        "all_skipped_fallback": (["1", "11"], ("def f(x): return x + 1", "1", "2")),
        "empty_generation_list": ([], ("def f(x): return x + 1", "1", "2")),
        "empty_input_boundary": (["2"], ("def f(x): return x + 1", "", "2")),
    }
    rows = []
    for name, args_tuple in cases.items():
        observed = fn(args_tuple)
        intended = reference_per_candidate(fn, args_tuple)
        rows.append({
            "case": name,
            "generations": args_tuple[0],
            "input": args_tuple[1][1],
            "expected_output": args_tuple[1][2],
            "observed": observed,
            "intended_per_candidate": intended,
            "observed_pass_at_1": pass_at_one(observed),
            "intended_pass_at_1": pass_at_one(intended),
            "same": observed == intended,
        })
    result = {
        "upstream_commit": COMMIT,
        "upstream_sha256": digest,
        "function": "evaluate_score",
        "cases": rows,
        "finding": {
            "mixed_observed": rows[2]["observed"],
            "mixed_intended": rows[2]["intended_per_candidate"],
            "empty_input_observed": rows[-1]["observed"],
            "empty_input_intended": rows[-1]["intended_per_candidate"],
        },
    }
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    output = Path(args.output) if args.output else Path(args.upstream).with_name("witness-output.json")
    output.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

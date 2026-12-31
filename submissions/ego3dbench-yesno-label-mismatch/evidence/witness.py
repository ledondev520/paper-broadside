#!/usr/bin/env python3
"""Standard-library AST witness for the fixed Ego3D-Bench evaluator."""
import argparse
import ast
import contextlib
import hashlib
import io
import json
import pathlib
import re
import tempfile

EXPECTED_SHA256 = "d83db4c26bf42ff91183f4fc2a648e8d92747d3744e3582f9060ba9fef7e33d4"


def load_upstream(path):
    data = pathlib.Path(path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: {digest}")
    tree = ast.parse(data.decode("utf-8"), filename=path)
    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    needed = {"extract_number_from_answer_tag_mult_choice", "eval_multi_choice"}
    missing = needed - functions.keys()
    if missing:
        raise SystemExit(f"missing functions: {sorted(missing)}")
    module = ast.Module(body=[functions[name] for name in needed], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {"json": json}
    exec(compile(module, path, "exec"), namespace)
    return data, tree, namespace, functions


def comparison_test(function_node):
    for node in ast.walk(function_node):
        if isinstance(node, ast.If) and node.lineno == 45:
            return node.test
    raise SystemExit("comparison expression not found at expected line")


def evaluate_comparison(namespace, expression, prediction, ground_truth):
    expr = ast.Expression(body=expression)
    ast.fix_missing_locations(expr)
    namespace["data"] = {"Processed_Pred": prediction, "GT": ground_truth}
    return bool(eval(compile(expr, "<upstream-comparison>", "eval"), namespace))


def run_eval(namespace, function, rows):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
        handle.flush()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            function(handle.name)
    return re.sub(r"Accuracy of .* is:", "Accuracy of <temporary-log> is:", output.getvalue().strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True)
    args = parser.parse_args()
    data, tree, namespace, functions = load_upstream(args.upstream)
    extract = namespace["extract_number_from_answer_tag_mult_choice"]
    evaluate = namespace["eval_multi_choice"]
    expression = comparison_test(functions["eval_multi_choice"])

    boundary_inputs = {
        "tagged_A": "<answer>A</answer>",
        "tagged_yes": "<answer>yes</answer>",
        "plain_B": "B",
        "missing_closing_tag": "<answer>A",
        "missing_opening_tag": "A</answer>",
        "empty": "",
    }
    extracted = {name: extract(value) for name, value in boundary_inputs.items()}
    comparisons = {
        "normal_tagged_A_against_A": evaluate_comparison(
            namespace, expression, boundary_inputs["tagged_A"], "A"
        ),
        "compliant_yes_no_against_A": evaluate_comparison(
            namespace, expression, boundary_inputs["tagged_yes"], "A"
        ),
        "plain_B_against_b": evaluate_comparison(
            namespace, expression, boundary_inputs["plain_B"], "b"
        ),
    }
    rows = [
        {"Processed_Pred": boundary_inputs["tagged_A"], "GT": "A"},
        {"Processed_Pred": boundary_inputs["tagged_yes"], "GT": "A"},
        {"Processed_Pred": boundary_inputs["plain_B"], "GT": "B"},
        {"Processed_Pred": boundary_inputs["missing_closing_tag"], "GT": "A"},
    ]
    nonempty_stdout = run_eval(namespace, evaluate, rows)
    empty_file_exception = None
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as empty:
        try:
            evaluate(empty.name)
        except Exception as exc:  # exercise the real empty-input failure branch
            empty_file_exception = type(exc).__name__

    result = {
        "upstream_file": "utils/eval.py",
        "upstream_sha256": hashlib.sha256(data).hexdigest(),
        "ast_nodes_executed": [
            "extract_number_from_answer_tag_mult_choice",
            "eval_multi_choice",
            "eval_multi_choice line 45 comparison expression",
        ],
        "boundary_extractions": extracted,
        "comparison_results": comparisons,
        "eval_multi_choice_four_rows_stdout": nonempty_stdout,
        "empty_file_exception": empty_file_exception,
        "assertions": {
            "normal_tagged_A_is_correct": comparisons["normal_tagged_A_against_A"] is True,
            "yes_no_is_rejected_against_A": comparisons["compliant_yes_no_against_A"] is False,
            "plain_B_is_correct_against_lowercase_b": comparisons["plain_B_against_b"] is True,
            "four_row_accuracy_is_two_of_four": nonempty_stdout.endswith("0.5"),
            "empty_file_hits_zero_division": empty_file_exception == "ZeroDivisionError",
        },
    }
    if not all(result["assertions"].values()):
        raise SystemExit(json.dumps(result, ensure_ascii=False))
    out = pathlib.Path(__file__).with_name("witness-results.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

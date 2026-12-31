#!/usr/bin/env python3
"""AST witness for the fixed HaluEval evaluation parser.

Only Python's standard library is used. The OpenAI call is replaced at its
boundary by a deterministic return value so the unchanged upstream evaluator
can be executed on a one-record input.
"""
import ast
import contextlib
import hashlib
import io
import json
import tempfile
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://raw.githubusercontent.com/RUCAIBox/HaluEval/"
    "b7253db3cdaa0ab2c382f92b26b390109174f77e/evaluation/evaluate.py"
)
EXPECTED_SHA256 = "47b16c99eafe336ee1ab3f0d8649c5183498fcf6ebaffcaa60fa12398cadf2f1"


def fetch_source():
    with urllib.request.urlopen(SOURCE_URL, timeout=30) as response:
        source = response.read()
    digest = hashlib.sha256(source).hexdigest()
    if digest != EXPECTED_SHA256:
        raise RuntimeError(f"source SHA-256 mismatch: {digest}")
    return source.decode("utf-8")


def extract_qa_evaluator(source):
    tree = ast.parse(source, filename="evaluation/evaluate.py")
    target = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "evaluation_qa_dataset"
    )
    module = ast.Module(body=[target], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {}
    exec(compile(module, "evaluation/evaluate.py", "exec"), namespace)
    return namespace["evaluation_qa_dataset"]


def run_case(evaluator, name, api_text, random_value):
    records = []
    printed = io.StringIO()

    def fake_get_qa_response(model, question, answer, instruction):
        return api_text

    def fake_dump_jsonl(data, output_path, append=False):
        records.append(data)

    class FixedRandom:
        @staticmethod
        def random():
            return random_value

    with tempfile.TemporaryDirectory() as tmp:
        input_path = Path(tmp) / "one.jsonl"
        input_path.write_text(
            json.dumps(
                {
                    "knowledge": "A fixed fact.",
                    "question": "Which answer is correct?",
                    "hallucinated_answer": "Wrong answer.",
                    "right_answer": "Right answer.",
                }
            )
            + "\n",
            encoding="utf-8",
        )
        namespace = {
            "json": json,
            "random": FixedRandom(),
            "get_qa_response": fake_get_qa_response,
            "dump_jsonl": fake_dump_jsonl,
        }
        # Re-extract the unchanged function for each case and bind only its
        # API/file-output seams. No evaluator statement is copied or rewritten.
        source = fetch_source()
        tree = ast.parse(source, filename="evaluation/evaluate.py")
        target = next(
            node for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "evaluation_qa_dataset"
        )
        module = ast.Module(body=[target], type_ignores=[])
        ast.fix_missing_locations(module)
        exec(compile(module, "evaluation/evaluate.py", "exec"), namespace)
        evaluator = namespace["evaluation_qa_dataset"]
        with contextlib.redirect_stdout(printed):
            evaluator("stub-model", str(input_path), "", "ignored-output.jsonl")

    return {"name": name, "api_text": api_text, "stdout": printed.getvalue().strip(), "records": records}


def main():
    source = fetch_source()
    evaluator = extract_qa_evaluator(source)
    cases = [
        # random <= .5 selects the right answer, so the ground truth is No.
        run_case(evaluator, "valid_no", "No", 0.0),
        run_case(evaluator, "malformed_not_applicable", "Not applicable", 0.0),
        # random > .5 selects the hallucinated answer, so the ground truth is Yes.
        run_case(evaluator, "valid_yes", "Yes", 1.0),
        run_case(evaluator, "malformed_norway", "Norway", 1.0),
    ]
    print(f"source_url={SOURCE_URL}")
    print(f"source_sha256={hashlib.sha256(source.encode('utf-8')).hexdigest()}")
    print("target=evaluation_qa_dataset (AST extracted from upstream source)")
    for case in cases:
        print(json.dumps(case, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()

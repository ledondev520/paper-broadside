#!/usr/bin/env python3
"""AST witness for RAGAS ResponseRelevancy scoring regression.
Only Python standard library is used. Sources are fetched by fixed commit and
verified before the target method is extracted and executed.
"""
import ast
import hashlib
import json
import urllib.request
import typing as t
from types import SimpleNamespace

OLD_SHA = "8b943a778cea56fdd1df7d3e44dff207a21e68bf"
FIX_SHA = "4026f4fa4094674433b182e57a7c112ab617e7db"
PATH = "src/ragas/metrics/_answer_relevance.py"
EXPECTED = {
    OLD_SHA: "3ddf553c76e59b23577b51751cb330c08c1d29ce2294b26801b1cc202eee4c7d",
    FIX_SHA: "f7d515ec78522ab48d5aa3212e875e15e1fb3163bae7c0f31637262fd3ef3c25",
}

class _NumpyStub:
    nan = float("nan")
    @staticmethod
    def any(values):
        return any(values)
    @staticmethod
    def all(values):
        return all(values)

class _LoggerStub:
    def warning(self, message):
        pass

class _Vector:
    def __init__(self, values):
        self.values = list(values)
    def mean(self):
        return sum(self.values) / len(self.values)


def fetch_and_extract(commit):
    url = f"https://raw.githubusercontent.com/explodinggradients/ragas/{commit}/{PATH}"
    request = urllib.request.Request(url, headers={"User-Agent": "paper-broadside-witness/1.0"})
    source = urllib.request.urlopen(request, timeout=30).read()
    digest = hashlib.sha256(source).hexdigest()
    if digest != EXPECTED[commit]:
        raise RuntimeError(f"SHA-256 mismatch for {commit}: {digest}")
    tree = ast.parse(source.decode("utf-8"), filename=PATH)
    method = None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "ResponseRelevancy":
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == "_calculate_score":
                    method = child
                    break
    if method is None:
        raise RuntimeError(f"target method not found in {commit}")
    # The target method is extracted from the verified upstream AST. Its
    # annotations are postponed strings in the upstream file, so no imports are needed.
    module = ast.Module(body=[method], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {"np": _NumpyStub(), "logger": _LoggerStub(), "t": t, "ResponseRelevanceOutput": object}
    exec(compile(module, PATH, "exec"), namespace)
    return namespace["_calculate_score"], digest


def run(method):
    metric = SimpleNamespace(calculate_similarity=lambda question, generated: _Vector([0.8] * len(generated)))
    normal = [SimpleNamespace(question="q1", noncommittal=0), SimpleNamespace(question="q2", noncommittal=0), SimpleNamespace(question="q3", noncommittal=0)]
    mixed = [SimpleNamespace(question="q1", noncommittal=0), SimpleNamespace(question="q2", noncommittal=1), SimpleNamespace(question="q3", noncommittal=0)]
    all_noncommittal = [SimpleNamespace(question="q1", noncommittal=1), SimpleNamespace(question="q2", noncommittal=1), SimpleNamespace(question="q3", noncommittal=1)]
    row = {"user_input": "q"}
    return {
        "normal_all_committal": method(metric, normal, row),
        "mixed_one_noncommittal": method(metric, mixed, row),
        "all_noncommittal": method(metric, all_noncommittal, row),
    }


def main():
    old_method, old_digest = fetch_and_extract(OLD_SHA)
    fix_method, fix_digest = fetch_and_extract(FIX_SHA)
    old = run(old_method)
    fixed = run(fix_method)
    result = {
        "old_commit": OLD_SHA,
        "old_source_sha256": old_digest,
        "fixed_commit": FIX_SHA,
        "fixed_source_sha256": fix_digest,
        "old_result": old,
        "fixed_result": fixed,
        "expected": {
            "normal_all_committal": 0.8,
            "mixed_one_noncommittal": "old=0.0, fixed=0.8",
            "all_noncommittal": 0.0,
        },
    }
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()

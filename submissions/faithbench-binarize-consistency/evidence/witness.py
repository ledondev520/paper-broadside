#!/usr/bin/env python3
"""AST witness for FaithBench's released binary label helper.

This script downloads one pinned upstream source file, verifies its SHA-256,
extracts get_sample_level_label with ast, and executes that exact function
against tiny stdlib-only sample/annotation stubs.
"""
from __future__ import annotations

import ast
import hashlib
import json
import urllib.request
from enum import Enum
from pathlib import Path
from typing import Any, List, Literal

COMMIT = "cf89797d82812c23b5d5e5c121f1d9b8983bbbce"
SOURCE_URL = f"https://raw.githubusercontent.com/vectara/FaithBench/{COMMIT}/scripts/binarize.py"
EXPECTED_SHA256 = "8d89ef1272ff03605bbd710ef5b56753238ee8c480eae64a6416601d39955562"


class FaithBenchLabel(str, Enum):
    Benign = "Benign"
    Questionable = "Questionable"
    Unwanted = "Unwanted"
    Unwanted_Intrinsic = "Unwanted.Intrinsic"
    Unwanted_Extrinsic = "Unwanted.Extrinsic"


class FaithBenchSample:  # annotation-only stub used while defining the AST-extracted function
    pass


class Annotation:
    def __init__(self, labels: list[FaithBenchLabel]):
        self.label = labels


class Sample:
    def __init__(self, *annotations: Annotation):
        self.annotations = list(annotations)


def fetch_source() -> str:
    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "paper-broadside-witness/1"})
    source = urllib.request.urlopen(request, timeout=30).read()
    observed = hashlib.sha256(source).hexdigest()
    if observed != EXPECTED_SHA256:
        raise RuntimeError(f"source SHA-256 mismatch: {observed} != {EXPECTED_SHA256}")
    return source.decode("utf-8")


def extract_and_execute(source: str):
    tree = ast.parse(source, filename="binarize.py")
    target = next(
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "get_sample_level_label"
    )
    module = ast.Module(body=[target], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace: dict[str, Any] = {
        "FaithBenchSample": FaithBenchSample,
        "FaithBenchLabel": FaithBenchLabel,
        "List": List,
        "Literal": Literal,
    }
    exec(compile(module, "<ast-extracted FaithBench get_sample_level_label>", "exec"), namespace)
    return namespace["get_sample_level_label"]


def main() -> None:
    source = fetch_source()
    scorer = extract_and_execute(source)
    hallucinated = [
        FaithBenchLabel.Questionable,
        FaithBenchLabel.Unwanted,
        FaithBenchLabel.Unwanted_Intrinsic,
        FaithBenchLabel.Unwanted_Extrinsic,
    ]
    cases = [
        ("consistent/no annotation", Sample(), 1),
        ("unwanted", Sample(Annotation([FaithBenchLabel.Unwanted])), 0),
        ("benign", Sample(Annotation([FaithBenchLabel.Benign])), 1),
        ("unwanted + benign, worst", Sample(Annotation([FaithBenchLabel.Unwanted, FaithBenchLabel.Benign])), 0),
    ]
    rows = []
    for name, sample, expected in cases:
        actual = scorer(sample, "worst", hallucinated)
        rows.append({"case": name, "expected_hallucination_indicator": expected, "actual": actual, "pass": actual == expected})
    result = {
        "source_url": SOURCE_URL,
        "commit": COMMIT,
        "source_sha256": EXPECTED_SHA256,
        "extraction": "ast FunctionDef get_sample_level_label, executed with stdlib-only stubs",
        "hallucinated_classes": [x.value for x in hallucinated],
        "cases": rows,
        "all_match_expected": all(row["pass"] for row in rows),
        "finding": "The upstream helper returns 0 for an unannotated consistent sample, although the paper defines the positive class as benign plus consistent. The same helper returns 0 for Unwanted and 1 for Benign, so only the empty-label early return is inconsistent.",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

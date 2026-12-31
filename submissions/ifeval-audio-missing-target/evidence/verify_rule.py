#!/usr/bin/env python3
"""Load selected upstream rule functions by AST and exercise every relevant branch.
Only Python's standard library is used. The upstream source stays outside this directory.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import io
from pathlib import Path

EXPECTED_SHA256 = "4757e39c0c4cffb75d25664e68f510fd05a3f37f5558451224b9c80c48e14d29"
REQUIRED_FUNCTIONS = {"format_test", "is_word_uppercase", "is_word_lowercase"}


def load_upstream(path: Path) -> dict[str, object]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    print(f"upstream_file={path.name}")
    print(f"sha256={digest}")
    if digest != EXPECTED_SHA256:
        raise SystemExit("SHA256_MISMATCH")
    tree = ast.parse(raw.decode("utf-8"), filename=str(path))
    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    missing = REQUIRED_FUNCTIONS - functions.keys()
    if missing:
        raise SystemExit("MISSING_FUNCTIONS=" + ",".join(sorted(missing)))
    # The selected functions use only re and each other. Compile the actual AST nodes
    # from the fixed file instead of reimplementing or copying upstream source.
    imports = [
        node
        for node in tree.body
        if isinstance(node, ast.Import)
        and any(alias.name == "re" for alias in node.names)
    ]
    selected = imports + [functions[name] for name in sorted(REQUIRED_FUNCTIONS)]
    module = ast.Module(body=selected, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace: dict[str, object] = {}
    exec(compile(module, filename="<fixed-upstream-ast>", mode="exec"), namespace, namespace)
    print("loaded_functions=" + ",".join(sorted(REQUIRED_FUNCTIONS)))
    return namespace


def semantic_oracle(text: str, target: str, case: str) -> bool:
    """Independent expectation for a targeted word-case requirement."""
    import re

    matches = re.findall(r"\b" + re.escape(target) + r"\b", text, re.IGNORECASE)
    if not matches:
        return False
    if case == "upper":
        return all(match.isupper() for match in matches)
    if case == "lower":
        return all(match.islower() for match in matches)
    raise ValueError(case)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True, type=Path)
    args = parser.parse_args()
    ns = load_upstream(args.upstream)
    format_test = ns["format_test"]
    upper = ns["is_word_uppercase"]
    lower = ns["is_word_lowercase"]

    checks = [
        ("rule5_present_upper", lambda: format_test("APPLE", "5", "apple"), True),
        ("rule5_wrong_case", lambda: format_test("apple", "5", "apple"), False),
        ("rule5_missing_target", lambda: format_test("banana", "5", "apple"), semantic_oracle("banana", "apple", "upper")),
        ("rule6_present_lower", lambda: format_test("apple", "6", "apple"), True),
        ("rule6_wrong_case", lambda: format_test("APPLE", "6", "apple"), False),
        ("rule6_missing_target", lambda: format_test("banana", "6", "apple"), semantic_oracle("banana", "apple", "lower")),
        ("empty_rule_skip", lambda: format_test("anything", "", ""), True),
    ]

    failed = False
    for name, call, expected in checks:
        observed = bool(call())
        status = "OK" if observed == expected else "MISMATCH"
        print(f"{name}: observed={observed} expected={expected} [{status}]")
        if observed != expected:
            failed = True

    # Exercise the explicit unknown-rule branch without retaining its diagnostic text.
    diagnostic = io.StringIO()
    with contextlib.redirect_stdout(diagnostic):
        unknown = bool(format_test("anything", "99", "x"))
    print(f"unknown_rule: observed={unknown} expected=False [{('OK' if not unknown else 'MISMATCH')}]")
    if unknown:
        failed = True

    # Call the helpers directly to cover both match and no-match branches.
    direct = [
        ("direct_upper_present", bool(upper("APPLE", "apple")), True),
        ("direct_upper_missing", bool(upper("banana", "apple")), False),
        ("direct_lower_present", bool(lower("apple", "apple")), True),
        ("direct_lower_missing", bool(lower("banana", "apple")), False),
    ]
    for name, observed, expected in direct:
        status = "OK" if observed == expected else "MISMATCH"
        print(f"{name}: observed={observed} expected={expected} [{status}]")
        if observed != expected:
            failed = True

    print("witness=" + ("CONFIRMED" if failed else "NOT_CONFIRMED"))
    # The two missing-target mismatches are the intended witness. A different failure
    # means the fixed source or extraction path changed and should stop review.
    intended = [
        bool(format_test("banana", "5", "apple")) is True,
        bool(format_test("banana", "6", "apple")) is True,
    ]
    if not all(intended):
        raise SystemExit("EXPECTED_UPSTREAM_BEHAVIOR_CHANGED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""stdlib-only AST witness for the fixed DAVIS _seg2bmap source.

The script never imports the upstream module. It reads the file named by
--upstream, checks its SHA-256, extracts the guard, branch, and index
expressions from _seg2bmap, and executes those exact AST expressions.
"""
import argparse
import ast
import copy
import hashlib
import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True

EXPECTED_SHA256 = (
    "a71bfb6d2da563ebf50251bda9876cf0b4b6193842543b0a3a286190529e26be"
)
EXPECTED_COMMIT = "ac7c43fca936f9722837b7fbd337d284ba37004b"


def compile_expression(node):
    expr = ast.Expression(body=copy.deepcopy(node))
    ast.fix_missing_locations(expr)
    return compile(expr, "<upstream AST expression>", "eval")


def load_upstream(path):
    raw = pathlib.Path(path).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != EXPECTED_SHA256:
        raise SystemExit(
            "upstream SHA-256 mismatch: expected %s, got %s"
            % (EXPECTED_SHA256, actual)
        )
    tree = ast.parse(raw.decode("utf-8"), filename=str(path))
    function = next(
        (
            node
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == "_seg2bmap"
        ),
        None,
    )
    if function is None:
        raise SystemExit("_seg2bmap was not found")

    guard = next(
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assert) and node.lineno == 150
    )
    branch = next(
        node
        for node in ast.walk(function)
        if isinstance(node, ast.If) and node.lineno == 167
    )
    i_assign = next(
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assign)
        and node.lineno == 175
        and any(isinstance(target, ast.Name) and target.id == "i" for target in node.targets)
    )
    j_assign = next(
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assign)
        and node.lineno == 174
        and any(isinstance(target, ast.Name) and target.id == "j" for target in node.targets)
    )
    write_assign = next(
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Assign) and node.lineno == 176
    )
    return actual, guard, branch, j_assign, i_assign, write_assign


def evaluate(nodes):
    _, guard, branch, j_assign, i_assign, write_assign = nodes
    guard_code = compile_expression(guard.test)
    branch_code = compile_expression(branch.test)
    j_code = compile_expression(j_assign.value)
    i_code = compile_expression(i_assign.value)
    write_module = ast.Module(body=[copy.deepcopy(write_assign)], type_ignores=[])
    ast.fix_missing_locations(write_module)
    write_code = compile(write_module, "<upstream AST assignment>", "exec")

    same_env = {
        "width": 8,
        "height": 4,
        "w": 8,
        "h": 4,
        "ar1": 2.0,
        "ar2": 2.0,
        "x": 0,
        "y": 0,
        "math": math,
    }
    resize_env = {
        "width": 4,
        "height": 2,
        "w": 8,
        "h": 4,
        "ar1": 2.0,
        "ar2": 2.0,
        "x": 4,
        "y": 0,
        "math": math,
    }
    invalid_height_env = {
        "width": 8,
        "height": 5,
        "w": 8,
        "h": 4,
        "ar1": 8 / 5,
        "ar2": 2.0,
        "x": 0,
        "y": 0,
        "math": math,
    }

    same_guard_passes = bool(eval(guard_code, {"__builtins__": {}}, same_env))
    resize_guard_passes = bool(eval(guard_code, {"__builtins__": {}}, resize_env))
    invalid_height_guard_passes = bool(
        eval(guard_code, {"__builtins__": {}}, invalid_height_env)
    )
    same_branch = bool(eval(branch_code, {"__builtins__": {}}, same_env))
    resize_branch = bool(eval(branch_code, {"__builtins__": {}}, resize_env))
    j_value = int(eval(j_code, {"__builtins__": {}}, resize_env))
    i_value = int(eval(i_code, {"__builtins__": {}}, resize_env))

    output_height = resize_env["height"]
    output_width = resize_env["width"]
    in_bounds = 0 <= j_value < output_height and 0 <= i_value < output_width

    class Grid:
        def __init__(self, height, width):
            self.height = height
            self.width = width
            self.cells = [[0 for _ in range(width)] for _ in range(height)]

        def __setitem__(self, key, value):
            row, col = key
            if not (0 <= row < self.height and 0 <= col < self.width):
                raise IndexError("grid index out of range")
            self.cells[row][col] = value

    grid = Grid(output_height, output_width)
    write_env = {"bmap": grid, "j": j_value, "i": i_value}
    try:
        exec(write_code, {"__builtins__": {}}, write_env)
        write_result = "write_succeeded"
    except IndexError as exc:
        write_result = type(exc).__name__ + ": " + str(exc)

    return {
        "upstream_commit": EXPECTED_COMMIT,
        "upstream_sha256": EXPECTED_SHA256,
        "source_nodes": {
            "guard_assert_line": 150,
            "same_size_branch_line": 167,
            "j_assignment_line": 174,
            "i_assignment_line": 175,
            "write_assignment_line": 176,
        },
        "normal_same_size": {
            "source_shape_h_w": [4, 8],
            "target_shape_h_w": [4, 8],
            "assertion_passes": same_guard_passes,
            "same_size_branch_taken": same_branch,
        },
        "valid_aspect_ratio_resize": {
            "source_shape_h_w": [4, 8],
            "target_shape_h_w": [2, 4],
            "assertion_passes": resize_guard_passes,
            "same_size_branch_taken": resize_branch,
            "fixture_boundary_pixel": {"y": 0, "x": 4},
            "j_from_upstream_expression": j_value,
            "i_from_upstream_expression": i_value,
            "output_valid_index_ranges": {
                "y": [0, output_height - 1],
                "x": [0, output_width - 1],
            },
            "assignment_in_bounds": in_bounds,
            "upstream_write_statement_result": write_result,
            "result": "the extracted upstream write raises IndexError for b[0][4] on a 2x4 output",
        },
        "invalid_height_control": {
            "source_shape_h_w": [4, 8],
            "target_shape_h_w": [5, 8],
            "guard_should_reject": True,
            "upstream_assertion_passes": invalid_height_guard_passes,
            "result": "guard incorrectly accepts height > source height",
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    nodes = load_upstream(args.upstream)
    result = evaluate(nodes)
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""AST witness for Graphormer's node-0 shortest-path reconstruction bug.

Only Python standard-library modules are used. The upstream target is Cython
(.pyx), so the witness extracts the exact upstream get_all_edges function and
removes only its Cython type declaration before ast.parse. The function body
and control flow are otherwise unchanged.
"""
import ast
import hashlib
import json
from collections import deque
import urllib.request

COMMITS = {
    "bug": {
        "commit": "2b0b9a7a7e7e0130fe5243f6c120885d8f25e063",
        "sha256": "97f769d185e2f09795900f92089468e84cc80befbff3b3a6edfbb0ba84177500",
    },
    "fixed": {
        "commit": "8a5c141200e5e9aea1ea1ff0c3bc8dc25c16915c",
        "sha256": "2f70d1b9eebde541ec0cb7244fffdcb467373ba15e60a9c7aa4e63dfb6735825",
    },
}
PATH = "graphormer/data/algos.pyx"


def fetch_source(commit):
    url = f"https://raw.githubusercontent.com/microsoft/Graphormer/{commit}/{PATH}"
    with urllib.request.urlopen(url, timeout=30) as response:
        source = response.read()
    return url, source


def extract_get_all_edges(source_bytes):
    """Parse the upstream function after a syntax-only Cython declaration removal."""
    source = source_bytes.decode("utf-8")
    lines = source.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("def get_all_edges("))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("def ")), len(lines))
    function_text = "\n".join(lines[start:end]) + "\n"
    function_text = function_text.replace("cdef unsigned int k =", "k =", 1)
    function_text = function_text.replace("cdef int k =", "k =", 1)
    module = ast.parse(function_text, filename=PATH, mode="exec")
    node = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == "get_all_edges")
    namespace = {}
    exec(compile(ast.Module(body=[node], type_ignores=[]), filename=PATH, mode="exec"), namespace)
    return namespace["get_all_edges"]


def shortest_path(adjacency, start, goal):
    queue = deque([(start, [start])])
    seen = {start}
    while queue:
        node, path = queue.popleft()
        if node == goal:
            return path
        for nxt in adjacency.get(node, ()):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, path + [nxt]))
    return None


def matrix(size, sentinel):
    return [[sentinel for _ in range(size)] for _ in range(size)]


def main():
    loaded = {}
    functions = {}
    for label, info in COMMITS.items():
        url, source = fetch_source(info["commit"])
        digest = hashlib.sha256(source).hexdigest()
        if digest != info["sha256"]:
            raise SystemExit(f"sha256 mismatch for {label}: {digest} != {info['sha256']}")
        loaded[label] = {"url": url, "sha256": digest, "bytes": len(source)}
        functions[label] = extract_get_all_edges(source)

    # Ordinary path with node 2 as the intermediate. Both versions agree.
    old_control = matrix(6, 0)
    old_control[3][5] = 2
    old_control_result = functions["bug"](old_control, 3, 5)

    new_control = matrix(6, -1)
    new_control[3][5] = 2
    new_control_result = functions["fixed"](new_control, 3, 5)

    # Trigger path 3 -> 0 -> 5. The small graph makes that shortest path explicit.
    expected_node_path = shortest_path({3: (0,), 0: (3, 5), 5: (0,)}, 3, 5)
    if expected_node_path != [3, 0, 5]:
        raise SystemExit("BFS control graph did not produce the expected shortest path")

    # In the buggy source, 0 is mistaken for the
    # no-intermediate sentinel. In the fix, -1 is the sentinel and node 0 is kept.
    old_trigger = matrix(6, 0)
    old_trigger[3][5] = 0
    old_trigger_result = functions["bug"](old_trigger, 3, 5)

    new_trigger = matrix(6, -1)
    new_trigger[3][5] = 0
    new_trigger_result = functions["fixed"](new_trigger, 3, 5)

    result = {
        "target": PATH + ":get_all_edges",
        "sources": loaded,
        "control": {"bug": old_control_result, "fixed": new_control_result},
        "node_0_trigger": {"expected_node_path": expected_node_path, "bug": old_trigger_result, "fixed": new_trigger_result},
    }
    if result["control"]["bug"] != [2] or result["control"]["fixed"] != [2]:
        raise SystemExit("normal control path failed")
    if result["node_0_trigger"]["bug"] != [] or result["node_0_trigger"]["fixed"] != [0]:
        raise SystemExit("node-0 trigger did not reproduce the expected divergence")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Stdlib-only AST witness for Dataset_M4's ragged-array regression."""
import ast
import hashlib
import json
import urllib.request

BUGGY_URL = "https://raw.githubusercontent.com/thuml/Time-Series-Library/6e01110dba954b293e5864b9aef79194a5d780f3/data_provider/data_loader.py"
FIXED_URL = "https://raw.githubusercontent.com/thuml/Time-Series-Library/e32e4d6229d5a3a7aedd64d9669027b2cc788524/data_provider/data_loader.py"


class BoolMask(list):
    def __invert__(self):
        return BoolMask(not x for x in self)


class FakeSeries(list):
    def __getitem__(self, key):
        if isinstance(key, BoolMask):
            return FakeSeries(x for x, keep in zip(self, key) if keep)
        return super().__getitem__(key)


class FakeArray(list):
    def __getitem__(self, key):
        if isinstance(key, BoolMask):
            return FakeArray(x for x, keep in zip(self, key) if keep)
        return super().__getitem__(key)


class FakeGroups:
    def __init__(self, values):
        self.values = values

    def __eq__(self, other):
        return BoolMask(x == other for x in self.values)


class FakeNumpy:
    @staticmethod
    def isnan(series):
        return BoolMask(x != x for x in series)

    @staticmethod
    def array(values, dtype=None):
        values = list(values)
        lengths = [len(x) for x in values if isinstance(x, (list, tuple, FakeSeries))]
        if dtype is None and lengths and len(set(lengths)) > 1:
            raise ValueError("setting an array element with a sequence")
        return FakeArray(values)


class FakeDataset:
    values = FakeArray([FakeSeries([1.0, 2.0]), FakeSeries([3.0, 4.0, 5.0])])
    groups = FakeGroups(["Yearly", "Yearly"])
    ids = FakeArray(["Y1", "Y2"])


class FakeM4Dataset:
    @staticmethod
    def load(training, dataset_file):
        return FakeDataset()


def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        data = response.read()
    return data.decode("utf-8"), hashlib.sha256(data).hexdigest()


def extract_method(source):
    tree = ast.parse(source)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Dataset_M4")
    method = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "__read_data__")
    return method


def run_method(source):
    method = extract_method(source)
    module = ast.Module(body=[ast.ClassDef(name="Harness", bases=[], keywords=[], body=[method], decorator_list=[])], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {"np": FakeNumpy, "M4Dataset": FakeM4Dataset}
    exec(compile(module, "<upstream Dataset_M4.__read_data__>", "exec"), namespace)
    obj = namespace["Harness"]()
    obj.flag = "train"
    obj.root_path = "synthetic-m4"
    obj.seasonal_patterns = "Yearly"
    try:
        obj.__read_data__()
    except Exception as exc:
        return {"status": "raises", "exception": type(exc).__name__, "message": str(exc), "line": method.lineno}
    return {
        "status": "ok",
        "line": method.lineno,
        "series_count": len(obj.timeseries),
        "series_lengths": [len(x) for x in obj.timeseries],
        "ids": list(obj.ids),
    }


def inspect(source):
    method = extract_method(source)
    assignments = [node for node in ast.walk(method) if isinstance(node, ast.Assign)]
    target = next(node for node in assignments if any(isinstance(t, ast.Name) and t.id == "training_values" for t in node.targets))
    call = next(node for node in ast.walk(target.value) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "array")
    has_object_dtype = any(keyword.arg == "dtype" and isinstance(keyword.value, ast.Name) and keyword.value.id == "object" for keyword in call.keywords)
    return {"assignment_line": target.lineno, "assignment_end_line": target.end_lineno, "has_object_dtype": has_object_dtype}


def main():
    output = {"witness": "Dataset_M4.__read_data__ AST execution with two unequal M4-like series"}
    for label, url in (("buggy_head", BUGGY_URL), ("fixed_pr857", FIXED_URL)):
        source, digest = fetch(url)
        output[label] = {"url": url, "sha256": digest, "ast": inspect(source), "run": run_method(source)}
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

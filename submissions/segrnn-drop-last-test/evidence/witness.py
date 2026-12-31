#!/usr/bin/env python3
"""Standard-library witness for SegRNN's test-loader truncation."""
import ast
import hashlib
import json
import urllib.request
from types import SimpleNamespace

BASE = "https://raw.githubusercontent.com/lss-1138/SegRNN"
SOURCES = {
    "original": {
        "url": f"{BASE}/5cbf01e4dc32/data_provider/data_factory.py",
        "sha256": "98f83b72488ff2cb5364fca2267bc0ab786e5c7aeed5f9f4e625b11cd9bd4c45",
    },
    "fixed": {
        "url": f"{BASE}/d1302489e5234dce2085a356b56b934f14b1e338/data_provider/data_factory.py",
        "sha256": "97a0243956a7d0c80e27b1148a40383410ad7693403a92b8bd7e241081a76982",
    },
}

class FakeDataset:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.n = 10
    def __len__(self):
        return self.n

class FakeDataLoader:
    def __init__(self, dataset, **kwargs):
        self.dataset = dataset
        self.kwargs = kwargs
        batch = kwargs["batch_size"]
        self.effective_samples = (len(dataset) // batch) * batch if kwargs["drop_last"] else len(dataset)


def load_function(raw):
    tree = ast.parse(raw.decode("utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "data_provider")
    namespace = {
        "data_dict": {"custom": FakeDataset},
        "Dataset_Pred": FakeDataset,
        "DataLoader": FakeDataLoader,
    }
    exec(compile(ast.Module(body=[node], type_ignores=[]), "data_factory.py", "exec"), namespace)
    return namespace["data_provider"]


def run(label, spec):
    raw = urllib.request.urlopen(spec["url"], timeout=30).read()
    got = hashlib.sha256(raw).hexdigest()
    if got != spec["sha256"]:
        raise SystemExit(f"SHA-256 mismatch for {label}: {got}")
    fn = load_function(raw)
    args = SimpleNamespace(
        data="custom", embed="fixed", batch_size=4, freq="h", root_path=".",
        data_path="synthetic.csv", seq_len=3, label_len=1, pred_len=2,
        features="M", target="value", num_workers=0,
    )
    dataset, loader = fn(args, "test")
    return {
        "label": label,
        "source_url": spec["url"],
        "source_sha256": got,
        "dataset_samples": len(dataset),
        "batch_size": loader.kwargs["batch_size"],
        "drop_last": loader.kwargs["drop_last"],
        "effective_samples": loader.effective_samples,
        "discarded_samples": len(dataset) - loader.effective_samples,
    }


if __name__ == "__main__":
    print(json.dumps({"witness": [run(label, spec) for label, spec in SOURCES.items()]}, ensure_ascii=False, sort_keys=True, indent=2))

#!/usr/bin/env python3
"""Pure-standard-library AST witness for the Diffusers consistency pipeline bug."""
import ast
import hashlib
import json
import random
import urllib.request

BUGGY_COMMIT = "a3159a156ea2e7de15ec981de18517ead8ba8a36"
FIXED_COMMIT = "40ce4fd2e77af6d2d1a41f30453824202d5469cb"
PATH = "src/diffusers/pipelines/consistency_models/pipeline_consistency_models.py"
BUGGY_URL = f"https://raw.githubusercontent.com/huggingface/diffusers/{BUGGY_COMMIT}/{PATH}"
FIXED_URL = f"https://raw.githubusercontent.com/huggingface/diffusers/{FIXED_COMMIT}/{PATH}"
EXPECTED_SHA = {
    BUGGY_COMMIT: "b7ac057c402faf5734485b7c6a529c67a6109ebb870c13648e68d9b826e544ba",
    FIXED_COMMIT: "0125feb92124a69624c53cf403eb8dc59b99b9745b828941517fbaad9131c34c",
}


class FakeTensor:
    def __init__(self, values):
        self.values = list(values)

    def to(self, _device):
        return self

    def cpu(self):
        return self

    def __repr__(self):
        return repr(self.values)


class FakeGenerator:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.device = "cpu"


class FakeTorch:
    int = "int"
    Tensor = type("Tensor", (), {})
    Generator = type("Generator", (), {})
    device = type("device", (), {})

    def __init__(self):
        self.global_rng = random.Random(0xC0DE)

    def randint(self, low, high, size, generator=None, device=None):
        rng = generator.rng if generator is not None else self.global_rng
        return FakeTensor([rng.randrange(low, high) for _ in range(size[0])])

    def tensor(self, values, dtype=None):
        del dtype
        if isinstance(values, int):
            values = [values]
        return FakeTensor(values)

    def cat(self, tensors):
        out = []
        for tensor in tensors:
            out.extend(tensor.values)
        return FakeTensor(out)



class Config:
    num_class_embeds = 10


class Unet:
    config = Config()


class Pipeline:
    unet = Unet()


def fetch(url, commit):
    with urllib.request.urlopen(url, timeout=30) as response:
        source = response.read()
    digest = hashlib.sha256(source).hexdigest()
    if digest != EXPECTED_SHA[commit]:
        raise SystemExit(f"sha256 mismatch for {commit}: {digest}")
    return source.decode("utf-8")


def extract_prepare_class_labels(source, filename):
    tree = ast.parse(source, filename=filename)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "ConsistencyModelPipeline":
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "prepare_class_labels":
                    module = ast.Module(body=[item], type_ignores=[])
                    ast.fix_missing_locations(module)
                    namespace = {"torch": fake_torch}
                    exec(compile(module, filename, "exec"), namespace)
                    return namespace[item.name]
    raise LookupError("ConsistencyModelPipeline.prepare_class_labels not found")


def values(tensor):
    return list(tensor.values)


fake_torch = FakeTorch()
buggy_source = fetch(BUGGY_URL, BUGGY_COMMIT)
fixed_source = fetch(FIXED_URL, FIXED_COMMIT)
buggy = extract_prepare_class_labels(buggy_source, PATH)
fixed = extract_prepare_class_labels(fixed_source, PATH)
pipe = Pipeline()

# Normal control: an explicit class label is unchanged by the implementation revision.
normal_buggy = values(buggy(pipe, 1, "cpu", class_labels=[3]))
normal_fixed = values(fixed(pipe, 1, "cpu", generator=None, class_labels=[3]))
if normal_buggy != [3] or normal_fixed != [3]:
    raise SystemExit("normal explicit-label control failed")

# Trigger: two fresh, equal-seed generators. The old pipeline never forwards them.
old_first = values(buggy(pipe, 4, "cpu", class_labels=None))
old_second = values(buggy(pipe, 4, "cpu", class_labels=None))
new_first = values(fixed(pipe, 4, "cpu", generator=FakeGenerator(123), class_labels=None))
new_second = values(fixed(pipe, 4, "cpu", generator=FakeGenerator(123), class_labels=None))

result = {
    "source": {
        "path": PATH,
        "buggy_commit": BUGGY_COMMIT,
        "buggy_sha256": EXPECTED_SHA[BUGGY_COMMIT],
        "fixed_commit": FIXED_COMMIT,
        "fixed_sha256": EXPECTED_SHA[FIXED_COMMIT],
        "ast_target": "ConsistencyModelPipeline.prepare_class_labels",
    },
    "normal_control": {
        "buggy_explicit_label": normal_buggy,
        "fixed_explicit_label": normal_fixed,
        "equal": normal_buggy == normal_fixed == [3],
    },
    "trigger": {
        "old_first": old_first,
        "old_second": old_second,
        "old_equal": old_first == old_second,
        "fixed_first": new_first,
        "fixed_second": new_second,
        "fixed_equal": new_first == new_second,
    },
}
print(json.dumps(result, ensure_ascii=False, sort_keys=True))

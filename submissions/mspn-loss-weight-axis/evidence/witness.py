#!/usr/bin/env python3
"""Run MSPNHead.loss from two fixed upstream commits with tiny stdlib tensors.

The source is fetched by URL, parsed with ast, and the real loss function body
is executed.  The stand-in tensors only carry shapes, so no ML dependency or
third-party code is needed for this shape contract check.
"""

import ast
import hashlib
import io
import json
import urllib.request


BEFORE_URL = (
    "https://raw.githubusercontent.com/open-mmlab/mmpose/"
    "de67839c2748bada18605ddfd283838f674acdc1/"
    "mmpose/models/heads/heatmap_heads/mspn_head.py"
)
AFTER_URL = (
    "https://raw.githubusercontent.com/open-mmlab/mmpose/"
    "e0eb5d4f4dd9844ad1bd1bc7caa3251f7c9eec60/"
    "mmpose/models/heads/heatmap_heads/mspn_head.py"
)


class Tensor:
    def __init__(self, shape, label="tensor", device="cpu"):
        self.shape = tuple(shape)
        self.label = label
        self.device = device

    def transpose(self, first, second):
        shape = list(self.shape)
        shape[first], shape[second] = shape[second], shape[first]
        return Tensor(shape, self.label + ".T", self.device)

    def __getitem__(self, item):
        if not isinstance(item, tuple):
            item = (item,)
        item = item + (slice(None),) * (len(self.shape) - len(item))
        out = []
        for size, selector in zip(self.shape, item):
            if isinstance(selector, int):
                if selector < 0:
                    selector += size
                if selector < 0 or selector >= size:
                    raise IndexError("tensor index out of range")
            else:
                out.append(size)
        return Tensor(out, self.label + "[index]", self.device)

    def __gt__(self, _other):
        return Tensor(self.shape, self.label + ">", self.device)

    def __add__(self, other):
        if isinstance(other, Tensor):
            if self.shape != other.shape:
                raise ValueError("loss shapes differ")
            return Tensor(self.shape, self.label + "+" + other.label, self.device)
        return self

    def __repr__(self):
        return f"Tensor(shape={self.shape})"


class TorchStub:
    @staticmethod
    def cat(tensors, dim=0):
        tensors = list(tensors)
        if not tensors:
            raise ValueError("cat needs tensors")
        shape = list(tensors[0].shape)
        for tensor in tensors[1:]:
            if len(tensor.shape) != len(shape):
                raise ValueError("rank mismatch")
            for axis, size in enumerate(tensor.shape):
                if axis != dim and size != shape[axis]:
                    raise ValueError("cat shape mismatch")
            shape[dim] += tensor.shape[dim]
        return Tensor(shape, "cat")

    @staticmethod
    def stack(tensors):
        tensors = list(tensors)
        if not tensors:
            raise ValueError("stack needs tensors")
        return Tensor((len(tensors),) + tensors[0].shape, "stack")

    @staticmethod
    def tensor(_value, device="cpu"):
        return Tensor((), "scalar", device)


class NNStub:
    class ModuleList(list):
        pass


def pose_pck_accuracy(**_kwargs):
    return None, 0.5, None


def to_numpy(value):
    return value


def extract_loss(source_text):
    tree = ast.parse(source_text)
    function = next(
        node for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "loss"
    )
    function = ast.FunctionDef(
        name="loss",
        args=function.args,
        body=function.body,
        decorator_list=[],
        returns=None,
        type_comment=None,
    )
    for arg in list(function.args.posonlyargs) + list(function.args.args) + list(function.args.kwonlyargs):
        arg.annotation = None
    function.args.vararg = None
    function.args.kwarg = None
    module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    namespace = {
        "torch": TorchStub,
        "nn": NNStub,
        "pose_pck_accuracy": pose_pck_accuracy,
        "to_numpy": to_numpy,
    }
    exec(compile(module, "mspn_head.py", "exec"), namespace)
    return namespace["loss"]


class Labels:
    def __init__(self, weights):
        self.keypoint_weights = weights


class Field:
    def __init__(self, heatmaps):
        self.heatmaps = heatmaps


class Sample:
    def __init__(self, weights, levels):
        self.gt_instance_labels = Labels(weights)
        self.gt_fields = levels


class LossModule:
    def __call__(self, _prediction, target, target_weights):
        expected = (target.shape[0], target.shape[1])
        observed = target_weights.shape
        if observed != expected:
            raise ValueError(
                f"target_weights shape {observed} != expected {expected}"
            )
        return Tensor((), "loss")


class Head:
    def __init__(self, loss_function):
        self.loss_function = loss_function
        self.num_stages = 1
        self.num_units = 1
        self.level_indices = [0]
        self.loss_module = LossModule()

    def forward(self, _feats):
        return [Tensor((2, 3, 2, 2), "prediction")]


def source(url):
    with urllib.request.urlopen(url) as response:
        data = response.read()
    return data.decode("utf-8"), hashlib.sha256(data).hexdigest()


def run_case(label, function, levels, level_count):
    # Each sample has L supervision levels, N=1 instance and K=3 joints.
    weights = Tensor((level_count, 1, 3), "weights")
    fields = [
        Field(Tensor((3, 2, 2), f"gt-level-{i}"))
        for i in range(level_count)
    ]
    samples = [Sample(weights, fields), Sample(weights, fields)]
    head = Head(function)
    head.level_indices = levels
    try:
        result = function(head, None, samples, {})
    except Exception as exc:  # the exception is the observed contract result
        return {"label": label, "status": "error", "error": type(exc).__name__ + ": " + str(exc)}
    return {
        "label": label,
        "status": "ok",
        "loss_shape": result["loss_kpt"].shape,
        "acc_shape": result["acc_pose"].shape,
    }


def main():
    before_text, before_sha = source(BEFORE_URL)
    after_text, after_sha = source(AFTER_URL)
    before = extract_loss(before_text)
    after = extract_loss(after_text)
    output = {
        "before_sha256": before_sha,
        "after_sha256": after_sha,
        "normal_single_level_control": run_case(
            "before L=1 control", before, [0], 1
        ),
        "minimal_multilevel_counterexample_before": run_case(
            "before L=2", before, [0], 2
        ),
        "minimal_multilevel_counterexample_after": run_case(
            "after L=2", after, [0], 2
        ),
        "ast": "parsed and executed MSPNHead.loss from both URLs",
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

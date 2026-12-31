#!/usr/bin/env python3
"""Pure-stdlib witness for the fixed Graph WaveNet source commit.

It fetches model.py, checks its digest, AST-extracts gwnet, then executes the
class with a small shape-only stand-in for the PyTorch operators.  No weights,
randomness, filesystem paths, or third-party modules are used.
"""
import ast
import hashlib
import io
import json
import urllib.request

SOURCE_URL = (
    "https://raw.githubusercontent.com/nnzhan/Graph-WaveNet/"
    "6b162e80c59a1d494809252eca055cff93dc66b1/model.py"
)
EXPECTED_SHA256 = "f357319260657716c18916d691d31179e2380dcb882b9c41556c9a55912f1059"


class FakeTensor:
    def __init__(self, shape):
        self.shape = tuple(shape)

    def size(self, dim=None):
        return self.shape if dim is None else self.shape[dim]

    def __getitem__(self, key):
        # The witness reaches this only after the Conv1d gate in the upstream
        # forward.  Keep enough indexing semantics for a future fixed path.
        if isinstance(key, tuple):
            shape = list(self.shape)
            for i, part in enumerate(key):
                if isinstance(part, int):
                    shape[i] = None
            shape = tuple(s for s in shape if s is not None)
            return FakeTensor(shape)
        return self

    def __add__(self, other):
        return self

    def __mul__(self, other):
        return self

    def __repr__(self):
        return "FakeTensor(shape=%r)" % (self.shape,)


class Module:
    def __init__(self):
        pass


class ModuleList(list):
    pass


class Parameter:
    def __init__(self, value, requires_grad=True):
        self.value = value
        self.requires_grad = requires_grad

    def to(self, device):
        return self


class Conv2d(Module):
    def __init__(self, in_channels, out_channels, kernel_size, dilation=1, **kwargs):
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.kernel_size = tuple(kernel_size) if isinstance(kernel_size, (tuple, list)) else (kernel_size, kernel_size)
        self.dilation = dilation

    def __call__(self, x):
        if len(x.shape) != 4:
            raise RuntimeError("Conv2d expected rank 4, got rank %d" % len(x.shape))
        b, _, nodes, length = x.shape
        temporal = length - self.dilation * (self.kernel_size[1] - 1)
        if temporal <= 0:
            raise RuntimeError("Conv2d temporal output is non-positive")
        return FakeTensor((b, self.out_channels, nodes, temporal))


class Conv1d(Module):
    def __init__(self, in_channels, out_channels, kernel_size, dilation=1, **kwargs):
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.kernel_size = (kernel_size,) if isinstance(kernel_size, int) else tuple(kernel_size)
        self.dilation = dilation

    def __call__(self, x):
        if len(x.shape) != 3:
            raise RuntimeError("Conv1d expected rank 3 (N,C,L), got rank %d" % len(x.shape))
        length = x.shape[2] - self.dilation * (self.kernel_size[0] - 1)
        if length <= 0:
            raise RuntimeError("Conv1d temporal output is non-positive")
        return FakeTensor((x.shape[0], self.out_channels, length))


class BatchNorm2d(Module):
    def __init__(self, channels):
        self.channels = channels


class Functional:
    @staticmethod
    def pad(x, padding, *args, **kwargs):
        left, right, top, bottom = padding
        return FakeTensor((x.shape[0], x.shape[1], x.shape[2] + top + bottom, x.shape[3] + left + right))

    @staticmethod
    def relu(x):
        return x

    @staticmethod
    def dropout(x, *args, **kwargs):
        return x


class NN:
    Module = Module
    ModuleList = ModuleList
    Parameter = Parameter
    Conv1d = Conv1d
    Conv2d = Conv2d
    BatchNorm2d = BatchNorm2d
    functional = Functional


class Torch:
    @staticmethod
    def tanh(x):
        return x

    @staticmethod
    def sigmoid(x):
        return x

    @staticmethod
    def randn(*shape):
        return FakeTensor(shape)


class F:
    @staticmethod
    def relu(x):
        return x

    @staticmethod
    def softmax(x, *args, **kwargs):
        return x


def extract_and_execute(source):
    tree = ast.parse(source, filename="model.py")
    target = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "gwnet")
    module = ast.Module(body=[target], type_ignores=[])
    namespace = {"nn": NN(), "torch": Torch(), "F": F()}
    exec(compile(module, "model.py::gwnet", "exec"), namespace, namespace)
    return namespace["gwnet"]


def main():
    with urllib.request.urlopen(SOURCE_URL, timeout=30) as response:
        source = response.read()
    digest = hashlib.sha256(source).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("source sha256 mismatch: %s" % digest)

    GWN = extract_and_execute(source.decode("utf-8"))
    model = GWN(
        device="cpu", num_nodes=3, supports=[], gcn_bool=False,
        addaptadj=False, in_dim=2, out_dim=12, residual_channels=4,
        dilation_channels=4, skip_channels=4, end_channels=4,
        kernel_size=2, blocks=1, layers=1,
    )
    x4 = FakeTensor((1, 2, 3, 8))
    filter_ok = model.filter_convs[0](x4)

    # Normal API control: Conv1d itself works for its documented rank-3 shape.
    conv1d_control = Conv1d(2, 4, 2)(FakeTensor((1, 2, 8)))
    conv2d_control = Conv2d(2, 4, (1, 2))(x4)

    result = {
        "source_url": SOURCE_URL,
        "source_sha256": digest,
        "ast_target": "gwnet",
        "input_shape": x4.shape,
        "filter_conv2d_control": {"status": "ok", "shape": filter_ok.shape},
        "conv1d_rank3_control": {"status": "ok", "shape": conv1d_control.shape},
        "conv2d_rank4_control": {"status": "ok", "shape": conv2d_control.shape},
    }
    try:
        model.forward(x4)
    except Exception as exc:
        result["upstream_forward"] = {
            "status": "triggered_counterexample",
            "exception": type(exc).__name__,
            "message": str(exc),
        }
    else:
        result["upstream_forward"] = {"status": "unexpectedly_completed"}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

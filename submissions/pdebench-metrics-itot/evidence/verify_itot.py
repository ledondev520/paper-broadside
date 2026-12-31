#!/usr/bin/env python3
"""Load the upstream metrics() function by AST and trigger its one-batch path.
Only Python's standard library is used. The upstream file is never copied here.
"""
from __future__ import annotations
import argparse, ast, hashlib, types

EXPECTED_SHA256 = "f2ffecdc9d25cec2f2095368b7cff3c12cd665f8eba4e35721961bb5007f89dd"

class FakeTensor:
    shape = (1, 2, 2, 1)
    def to(self, _device): return self
    def reshape(self, _shape): return self
    def __getitem__(self, _key): return self
    def permute(self, *_dims): return self
    def unsqueeze(self, _dim): return self
    def __sub__(self, _other): return self
    def __pow__(self, _other): return self
    def __add__(self, _other): return self
    def __radd__(self, _other): return self
    def __truediv__(self, _other): return self
    def __mul__(self, _other): return self
    def __rmul__(self, _other): return self

class FakeScalar:
    def __init__(self, value=1.0): self.value = value
    @property
    def data(self): return self
    def cpu(self): return self
    def __add__(self, other): return FakeScalar(self.value + getattr(other, "value", other))
    def __radd__(self, other): return self.__add__(other)
    def __format__(self, spec): return format(self.value, spec)
    def __truediv__(self, other):
        if other == 0:
            raise ZeroDivisionError("upstream metrics() divides by itot=0 after one batch")
        return FakeScalar(self.value / other)

class NoGrad:
    def __enter__(self): return self
    def __exit__(self, *_): return False

class FakeTorch:
    def no_grad(self): return NoGrad()
    def cat(self, _items, _dim=None, dim=None): return FakeTensor()
    def zeros(self, _shape): return FakeTensor()
    def mean(self, _x, dim=None): return FakeTensor()
    def sqrt(self, _x): return FakeTensor()

def load_metrics(upstream):
    raw = open(upstream, "rb").read()
    got = hashlib.sha256(raw).hexdigest()
    if got != EXPECTED_SHA256:
        raise SystemExit(f"SHA256 mismatch: {got}")
    tree = ast.parse(raw.decode("utf-8"), filename=upstream)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "metrics")
    module = ast.Module(body=[node], type_ignores=[])
    ast.fix_missing_locations(module)
    ns = {"torch": FakeTorch(), "np": types.SimpleNamespace(array=lambda x: x),
          "logger": types.SimpleNamespace(info=lambda *_: None),
          "metric_func": lambda *args, **kwargs: (FakeScalar(),) * 6,
          "device": "cpu"}
    exec(compile(module, upstream, "exec"), ns)
    return ns["metrics"], got, node.lineno, node.end_lineno

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upstream", required=True)
    args = ap.parse_args()
    fn, digest, start, end = load_metrics(args.upstream)
    class Model:
        def __call__(self, *_args): return FakeTensor()
    batch = (FakeTensor(), FakeTensor(), FakeTensor())
    print(f"upstream_sha256={digest}")
    print(f"loaded_function=metrics lines={start}-{end}")
    for mode in ("FNO", "Unet"):
        for n in (0, 1, 2, 3):
            print(f"mode={mode} batches={n}")
            try:
                current_batch = batch if mode == "FNO" else batch[:2]
                out = fn([current_batch] * n, Model(), 1.0, 1.0, 1.0, False, 0, "control", 0, 1, 0, 1, 0, 1,
                         mode=mode, initial_step=1)
            except (ZeroDivisionError, UnboundLocalError) as exc:
                print(f"observed={type(exc).__name__}: {exc}")
                continue
            print(f"observed=completed; reported_first_metric={out[0] if out else 'none'}")
    try:
        fn([], Model(), 1.0, 1.0, 1.0, False, 0, "control", 0, 1, 0, 1, 0, 1,
           mode="PINN", initial_step=1)
    except NotImplementedError:
        print("mode=PINN observed=NotImplementedError (intentional skip branch)")
    print("result=DENOMINATOR_IS_ZERO_FOR_N_LE_1_AND_N_MINUS_1_FOR_N_GT_1")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

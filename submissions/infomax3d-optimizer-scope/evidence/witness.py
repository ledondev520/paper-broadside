#!/usr/bin/env python3
"""Pure-standard-library witness for the DeepChem InfoMax3D optimizer scope."""
import ast
import hashlib
import itertools
import json
import urllib.request
from pathlib import Path

DEEP_COMMIT = "455d07f3e17e880a4d980b5b0365e4a02b417e14"
OFFICIAL_COMMIT = "5cd32629c690e119bcae8726acedefdb0aa037fc5"
SOURCES = {
    "deepchem_gnn3d.py": (
        f"https://raw.githubusercontent.com/deepchem/deepchem/{DEEP_COMMIT}/deepchem/models/torch_models/gnn3d.py",
        "a88928cbb79375bb45cede3ea9c687b56d84dda90a4f00d76f1fe93cc64374f2",
    ),
    "deepchem_torch_model.py": (
        f"https://raw.githubusercontent.com/deepchem/deepchem/{DEEP_COMMIT}/deepchem/models/torch_models/torch_model.py",
        "9a0dc80635f10b69126eff2ef5973dac9cf9ed4f3527c1dba1c7f8835f1b9d5d",
    ),
    "deepchem_modular.py": (
        f"https://raw.githubusercontent.com/deepchem/deepchem/{DEEP_COMMIT}/deepchem/models/torch_models/modular.py",
        "b26129605d223a46cfff267238d44e796e1a1645f8ed4334c893f01edb7b1444",
    ),
    "official_trainer.py": (
        f"https://raw.githubusercontent.com/HannesStark/3DInfomax/{OFFICIAL_COMMIT}/trainer/self_supervised_trainer.py",
        "419e4fa270aac22411f4dd9560925369a742bc2fc3f6bf692bc0a6e2724fd9a6",
    ),
}


def fetch_sources():
    texts = {}
    records = {}
    for name, (url, expected) in SOURCES.items():
        data = urllib.request.urlopen(url, timeout=30).read()
        got = hashlib.sha256(data).hexdigest()
        if got != expected:
            raise AssertionError(f"SHA-256 mismatch for {name}: {got} != {expected}")
        texts[name] = data.decode("utf-8")
        records[name] = {"url": url, "sha256": got, "bytes": len(data)}
    return texts, records


def extract_method(source, class_name, method_name, filename):
    tree = ast.parse(source, filename=filename)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                    module = ast.Module(body=[child], type_ignores=[])
                    ast.fix_missing_locations(module)
                    namespace = {"LearningRateSchedule": type("LearningRateSchedule", (), {}),
                                 "chain": itertools.chain}
                    exec(compile(module, filename, "exec"), namespace)
                    return namespace[method_name], child
    raise LookupError(f"{class_name}.{method_name} not found in {filename}")


def component_calls(method_node):
    names = []
    for node in ast.walk(method_node):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Subscript):
            continue
        value = node.func.value
        if (isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name)
                and value.value.id == "self" and value.attr == "components"):
            sl = node.func.slice
            if isinstance(sl, ast.Constant) and isinstance(sl.value, str):
                names.append(sl.value)
    return names


class ProbeModule:
    def __init__(self, name):
        self.name = name

    def parameters(self):
        return [f"{self.name}:weight", f"{self.name}:bias"]

    def named_parameters(self):
        return [(f"{self.name}.weight", f"{self.name}:weight"),
                (f"{self.name}.bias", f"{self.name}:bias")]


class ProbeOptimizer:
    def __init__(self):
        self.learning_rate = 0.001
        self.captured = None

    def _create_pytorch_optimizer(self, params):
        self.captured = list(params)
        return {"captured": self.captured}


class ProbeEnsure:
    def __init__(self, model):
        self._built = False
        self.model = model
        self.optimizer = ProbeOptimizer()


def run_deepchem(build_model, ensure_built, components):
    holder = type("Holder", (), {})()
    holder.components = components
    model = build_model(holder)
    probe = ProbeEnsure(model)
    ensure_built(probe)
    return model, probe.optimizer.captured


def main():
    texts, records = fetch_sources()
    build_model, build_node = extract_method(
        texts["deepchem_gnn3d.py"], "InfoMax3DModular", "build_model", "gnn3d.py")
    ensure_built, _ = extract_method(
        texts["deepchem_torch_model.py"], "TorchModel", "_ensure_built", "torch_model.py")
    _, loss_node = extract_method(
        texts["deepchem_gnn3d.py"], "InfoMax3DModular", "loss_func", "gnn3d.py")
    modular_tree = ast.parse(texts["deepchem_modular.py"], filename="modular.py")
    modular_init = next(
        child for cls in modular_tree.body if isinstance(cls, ast.ClassDef) and cls.name == "ModularTorchModel"
        for child in cls.body if isinstance(child, ast.FunctionDef) and child.name == "__init__")
    official_init, _ = extract_method(
        texts["official_trainer.py"], "SelfSupervisedTrainer", "initialize_optimizer", "self_supervised_trainer.py")

    normal_components = {"model2d": ProbeModule("2d")}
    trigger_components = {"model2d": ProbeModule("2d"), "model3d": ProbeModule("3d")}
    normal_model, normal_seen = run_deepchem(build_model, ensure_built, normal_components)
    trigger_model, trigger_seen = run_deepchem(build_model, ensure_built, trigger_components)
    normal_expected = normal_components["model2d"].parameters()
    trigger_expected = normal_components["model2d"].parameters() + trigger_components["model3d"].parameters()

    if normal_model is not normal_components["model2d"]:
        raise AssertionError("normal model did not return model2d")
    if trigger_model is not trigger_components["model2d"]:
        raise AssertionError("pretraining model did not return model2d")
    if normal_seen != normal_expected:
        raise AssertionError(f"normal path changed unexpectedly: {normal_seen}")
    if trigger_seen != normal_expected:
        raise AssertionError(f"trigger path did not expose the expected omission: {trigger_seen}")
    if "3d:weight" in trigger_seen or "3d:bias" in trigger_seen:
        raise AssertionError("3D parameters unexpectedly reached the DeepChem optimizer probe")

    calls = component_calls(loss_node)
    if calls != ["model2d", "model3d"]:
        raise AssertionError(f"loss component calls changed: {calls}")

    class OfficialModel:
        def __init__(self, name):
            self.name = name
        def named_parameters(self):
            return [(f"{self.name}.weight", f"{self.name}:weight"),
                    (f"{self.name}.bias", f"{self.name}:bias")]

    class OfficialArgs:
        optimizer_params = {"lr": 0.001}

    class OfficialOptim:
        def __init__(self):
            self.groups = None
            self.kwargs = None
        def __call__(self, groups, **kwargs):
            self.groups = groups
            self.kwargs = kwargs
            return {"groups": groups}

    official_probe = type("OfficialProbe", (), {})()
    official_probe.model = OfficialModel("2d")
    official_probe.model3d = OfficialModel("3d")
    official_probe.args = OfficialArgs()
    official_optim = OfficialOptim()
    official_init(official_probe, official_optim)
    official_flat = [p for group in official_optim.groups for p in group["params"]]
    if official_flat != ["2d:weight", "2d:bias", "3d:weight", "3d:bias"]:
        raise AssertionError(f"official control did not include both encoders: {official_flat}")

    result = {
        "ast_exec": True,
        "deepchem_commit": DEEP_COMMIT,
        "official_commit": OFFICIAL_COMMIT,
        "sha256_verified": records,
        "source_ast": {
            "build_model_return_key": "model2d",
            "loss_func_component_calls": calls,
            "modular_init_assigns_model_and_components": sorted(
                target.attr for node in ast.walk(modular_init)
                if isinstance(node, ast.Assign)
                for target in node.targets if isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name) and target.value.id == "self"
                and target.attr in {"model", "components"}),
            "optimizer_expression": "self.optimizer._create_pytorch_optimizer(self.model.parameters())",
        },
        "normal_finetune_control": {
            "components": ["model2d"],
            "optimizer_parameters": normal_seen,
            "expected_parameters": normal_expected,
            "pass": normal_seen == normal_expected,
        },
        "pretraining_trigger": {
            "components": ["model2d", "model3d"],
            "loss_calls": calls,
            "optimizer_parameters": trigger_seen,
            "expected_parameters_if_both_components_train": trigger_expected,
            "missing_parameters": [p for p in trigger_expected if p not in trigger_seen],
            "pass": trigger_seen == normal_expected and trigger_seen != trigger_expected,
        },
        "official_repo_control": {
            "optimizer_parameters": official_flat,
            "pass": official_flat == trigger_expected,
        },
        "conclusion": "DeepChem default pretraining optimizer receives only model2d parameters; model3d is called by loss_func but omitted from the optimizer parameter list.",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

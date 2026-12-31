#!/usr/bin/env python3
"""AST witness for the ARES multi-dataset result-selection defect.
Only Python's standard library is used. Third-party source is fetched in memory.
"""
import ast
import hashlib
import json
import urllib.request

OLD_COMMIT = "86f1c3d7d022de8fcaddb623bac758fb0c592507"
FIX_COMMIT = "8396a800cd67d193e32c1c5241bc37dab6cc800d"
PATH = "ares/RAG_Automatic_Evaluation/LLMJudge_RAG_Compared_Scoring.py"
BASE = "https://raw.githubusercontent.com/stanford-futuredata/ARES/{}/{}"
OLD_SHA256 = "b7df474283468d3d2234b46f7c9349ac02d189a7429dd6172486daedeea1d756"
FIX_SHA256 = "7e8d9a772a9a756fb675bd5575238e9b6212d3c12cfd75a2a30e616125e4d36e"
OUTER_PATH = "ares/rag_scoring.py"
OUTER_OLD_SHA256 = "ce55791a756afaba06d340ae61efc02f01c46b3b067ed9ac4012ae0e4682033d"
OUTER_FIX_SHA256 = "6a41881e65b67f7bb18a8cc4afdfb43956176035f8ba513d6a0f7af10f4a904b"


def fetch(commit):
    url = BASE.format(commit, PATH)
    request = urllib.request.Request(url, headers={"User-Agent": "paper-broadside-witness/1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()
        status = response.status
    if status != 200:
        raise RuntimeError(f"HTTP {status}: {url}")
    return url, data


def fetch_outer(commit):
    url = BASE.format(commit, OUTER_PATH)
    request = urllib.request.Request(url, headers={"User-Agent": "paper-broadside-witness/1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()
        status = response.status
    if status != 200:
        raise RuntimeError(f"HTTP {status}: {url}")
    return url, data


def inspect_outer(source):
    tree = ast.parse(source.decode("utf-8"), filename=OUTER_PATH)
    fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "rag_scoring_config")
    dataset_loop = next(
        node for node in ast.walk(fn)
        if isinstance(node, ast.For)
        and isinstance(node.iter, ast.Name)
        and node.iter.id == "evaluation_datasets"
    )
    inside = [node.lineno for node in ast.walk(dataset_loop) if isinstance(node, ast.Return)]
    all_returns = [node.lineno for node in ast.walk(fn) if isinstance(node, ast.Return)]
    return {
        "function": fn.name,
        "function_lines": [fn.lineno, fn.end_lineno],
        "evaluation_datasets_loop_lines": [dataset_loop.lineno, dataset_loop.end_lineno],
        "all_return_lines": sorted(all_returns),
        "returns_inside_evaluation_datasets_loop": sorted(inside),
    }


def load_function(source):
    tree = ast.parse(source.decode("utf-8"), filename=PATH)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "evaluate_and_scoring_data")
    module = ast.Module(body=[node], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {
        "dict": dict,
        "len": len,
        "sum": sum,
        "str": str,
        "int": int,
        "sys": __import__("sys"),
        "tqdm": DummyTqdm,
        "print": lambda *args, **kwargs: None,
        "calculate_ppi": lambda *args: ([0.8, 0.9], [0.0, 0.0], [0.0, 0.0]),
    }
    exec(compile(module, PATH, "exec"), namespace)
    return namespace["evaluate_and_scoring_data"], node.lineno, node.end_lineno


class DummyTqdm:
    def __init__(self, iterable, **kwargs):
        self.iterable = iterable
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        return False
    def __iter__(self):
        return iter(self.iterable)
    def update(self, amount):
        pass


class FakeValues(list):
    def astype(self, _kind):
        return self


class NullMask:
    def all(self):
        return False


class FakeColumn:
    def __init__(self, values):
        self.values = FakeValues(values)
    def isnull(self):
        return NullMask()
    def tolist(self):
        return list(self.values)


class FakeFrame:
    def __init__(self, columns, size):
        self.columns = set(columns)
        self._data = {name: FakeColumn([1] * size) for name in columns}
    def __len__(self):
        return len(next(iter(self._data.values())).values)
    def __getitem__(self, key):
        return self._data[key]
    def __setitem__(self, key, values):
        self._data[key] = FakeColumn(list(values))
        self.columns.add(key)


class FakeTensor:
    def detach(self):
        return self
    def cpu(self):
        return self
    def numpy(self):
        return self
    def tolist(self):
        return [1, 0]


class FakeModel:
    def eval(self):
        pass


def run(function):
    labeled = FakeFrame(["Context_Relevance_Label", "prediction"], 2)
    unlabeled = FakeFrame(["Context_Relevance_Label", "prediction"], 3)
    params = {
        "test_set": unlabeled,
        "Y_labeled_predictions": FakeTensor(),
        "Y_labeled_dataset": labeled,
        "Y_labeled_dataloader": [],
        "Yhat_unlabeled_dataset": unlabeled,
        "alpha": 0.05,
        "num_trials": 1,
        "model": FakeModel(),
        "device": "cpu",
        "model_choice": "stub",
        "context_relevance_system_prompt": None,
        "answer_faithfulness_system_prompt": None,
        "answer_relevance_system_prompt": None,
        "few_shot_examples": None,
        "metric": None,
        "prediction_column": "prediction",
        "label_column": "Context_Relevance_Label",
        "test_set_selection": "second.tsv",
        # These lists already contain the first dataset's result. The function
        # appends the current dataset before selecting the return value.
        "LLM_judge_ratio_predictions": [0.11],
        "validation_set_lengths": [10],
        "validation_set_ratios": [0.31],
        "ppi_confidence_intervals": [[0.1, 0.2]],
        "accuracy_scores": [0.41],
        "results": {"accuracy": 0.42},
        "checkpoint": "checkpoint-stub",
        "llm_judge": "gpt-stub",
        "vllm": False,
        "host_url": None,
        "request_delay": 0,
        "debug_mode": False,
        "prediction_filepath": "None",
    }
    result = function(params)
    return {
        "ARES_Prediction": result["ARES_Prediction"],
        "ARES_Confidence_Interval": result["ARES_Confidence_Interval"],
        "Number_of_Examples_in_Evaluation_Set": result["Number_of_Examples_in_Evaluation_Set"],
        "Ground_Truth_Performance": result["Ground_Truth_Performance"],
        "ARES_LLM_Judge_Accuracy_on_Ground_Truth_Labels": result["ARES_LLM_Judge_Accuracy_on_Ground_Truth_Labels"],
        "Evaluation_Set": result.get("Evaluation_Set"),
        "ground_truth_available": result["Ground_Truth_Performance"] is not None,
        "expected_current_dataset": {
            "ARES_Prediction": 0.85,
            "ARES_Confidence_Interval": [0.8, 0.9],
            "Number_of_Examples_in_Evaluation_Set": 3,
            "Ground_Truth_Performance": 1.0,
            "ARES_LLM_Judge_Accuracy_on_Ground_Truth_Labels": 0.42,
        },
    }


def main():
    old_url, old_source = fetch(OLD_COMMIT)
    fix_url, fix_source = fetch(FIX_COMMIT)
    outer_old_url, outer_old_source = fetch_outer(OLD_COMMIT)
    outer_fix_url, outer_fix_source = fetch_outer(FIX_COMMIT)
    old_hash = hashlib.sha256(old_source).hexdigest()
    fix_hash = hashlib.sha256(fix_source).hexdigest()
    outer_old_hash = hashlib.sha256(outer_old_source).hexdigest()
    outer_fix_hash = hashlib.sha256(outer_fix_source).hexdigest()
    assert old_hash == OLD_SHA256, (old_hash, OLD_SHA256)
    assert fix_hash == FIX_SHA256, (fix_hash, FIX_SHA256)
    assert outer_old_hash == OUTER_OLD_SHA256, (outer_old_hash, OUTER_OLD_SHA256)
    assert outer_fix_hash == OUTER_FIX_SHA256, (outer_fix_hash, OUTER_FIX_SHA256)
    outer_old = inspect_outer(outer_old_source)
    outer_fix = inspect_outer(outer_fix_source)
    assert outer_old["returns_inside_evaluation_datasets_loop"] == [165], outer_old
    assert outer_fix["returns_inside_evaluation_datasets_loop"] == [], outer_fix
    old_function, old_start, old_end = load_function(old_source)
    fix_function, fix_start, fix_end = load_function(fix_source)
    old_result = run(old_function)
    fix_result = run(fix_function)
    output = {
        "outer_call_chain": {
            "old": {"url": outer_old_url, "sha256": outer_old_hash, **outer_old},
            "fixed": {"url": outer_fix_url, "sha256": outer_fix_hash, **outer_fix},
            "interpretation": "The pinned old outer function returns at line 165 inside the evaluation_datasets loop, so it cannot naturally reach a second dataset. The inner [0] witness is conditional on a caller supplying lists that already contain multiple datasets.",
        },
        "old": {"url": old_url, "sha256": old_hash, "function_lines": [old_start, old_end], "result": old_result},
        "fixed": {"url": fix_url, "sha256": fix_hash, "function_lines": [fix_start, fix_end], "result": fix_result},
        "assertions": {
            "old_returns_first_dataset": old_result["ARES_Prediction"] == 0.11,
            "fixed_returns_current_dataset": abs(fix_result["ARES_Prediction"] - 0.85) < 1e-12,
            "fixed_adds_dataset_identity": fix_result["Evaluation_Set"] == "second.tsv",
        },
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

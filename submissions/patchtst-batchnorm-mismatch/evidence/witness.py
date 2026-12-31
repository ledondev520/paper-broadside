import ast
import json
import urllib.request
from types import SimpleNamespace

SOURCE_URLS = {
    "bad": "https://raw.githubusercontent.com/thuml/Time-Series-Library/77f11ea4bd3b32b42ff16e4f59f311fb78a08a6e/models/PatchTST.py",
    "fixed": "https://raw.githubusercontent.com/thuml/Time-Series-Library/4b919c9d0ec376d999a36a9e5c21205044cacb7c/models/PatchTST.py",
}

class Module:
    def __init__(self, *args, **kwargs):
        pass

class LayerNorm(Module):
    def __init__(self, *args, **kwargs):
        self.kind = "LayerNorm"
        self.args = args

class BatchNorm1d(Module):
    def __init__(self, *args, **kwargs):
        self.kind = "BatchNorm1d"
        self.args = args

class Sequential(Module):
    def __init__(self, *items):
        self.kind = "Sequential"
        self.items = items

class Dummy(Module):
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

class NN:
    Module = Module
    LayerNorm = LayerNorm
    BatchNorm1d = BatchNorm1d
    Sequential = Sequential
    Flatten = Dummy
    Linear = Dummy
    Dropout = Dummy

class Torch:
    nn = NN()

torch = Torch()
nn = torch.nn

class Encoder(Module):
    def __init__(self, layers, norm_layer=None):
        self.layers = layers
        self.norm_layer = norm_layer

class EncoderLayer(Dummy):
    pass
class AttentionLayer(Dummy):
    pass
class FullAttention(Dummy):
    pass
class PatchEmbedding(Dummy):
    pass


def load_model(version):
    source = urllib.request.urlopen(SOURCE_URLS[version], timeout=30).read().decode()
    tree = ast.parse(source)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    module = ast.Module(body=classes, type_ignores=[])
    ns = {
        "torch": torch,
        "nn": nn,
        "Encoder": Encoder,
        "EncoderLayer": EncoderLayer,
        "AttentionLayer": AttentionLayer,
        "FullAttention": FullAttention,
        "PatchEmbedding": PatchEmbedding,
    }
    exec(compile(ast.fix_missing_locations(module), "<upstream:PatchTST>", "exec"), ns)
    return ns["Model"]


def configs():
    return SimpleNamespace(
        task_name="long_term_forecast", seq_len=96, pred_len=24,
        d_model=16, factor=5, dropout=0.1, output_attention=False,
        n_heads=4, d_ff=32, activation="gelu", e_layers=1,
        enc_in=7, num_class=2,
    )


def describe(norm):
    if isinstance(norm, LayerNorm):
        return {"kind": "LayerNorm", "args": norm.args}
    return {"kind": norm.kind, "items": [getattr(x, "kind", type(x).__name__) for x in norm.items]}


def main():
    results = {}
    for version in ("bad", "fixed"):
        model = load_model(version)(configs())
        results[version] = describe(model.encoder.norm_layer)
    print(json.dumps(results, sort_keys=True))
    assert results["bad"]["kind"] == "LayerNorm"
    assert results["fixed"]["kind"] == "Sequential"
    assert results["fixed"]["items"] == ["Transpose", "BatchNorm1d", "Transpose"]
    print("PASS: AST-executed upstream Model.__init__ selects LayerNorm before PR #429 and BatchNorm wrapper after it")

if __name__ == "__main__":
    main()

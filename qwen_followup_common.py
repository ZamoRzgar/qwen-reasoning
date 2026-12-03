import json
from pathlib import Path

import llama_cpp

BASE = Path("/usr/share/ollama/.ollama/models")
MANIFEST = (BASE / "manifests/registry.ollama.ai/library/qwen2/7b").read_bytes()
LAYERS = {x["mediaType"].split(".")[-1]: x["digest"] for x in json.loads(MANIFEST)["layers"]}
def blob(kind):
    return BASE / "blobs" / LAYERS[kind].replace(":", "-")

SYSTEM = blob("system").read_text()
SETTINGS = dict(temperature=0, repeat_penalty=1.1, max_tokens=None,
                stop=json.loads(blob("params").read_text())["stop"])

def load_model():
    return llama_cpp.Llama(model_path=str(blob("model")), n_ctx=2048, n_threads=6,
                           n_threads_batch=8, n_gpu_layers=0, verbose=False)

def answer(model, prompt):
    rendered = f"<|im_start|>system\n{SYSTEM}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    model.reset()
    result = model(rendered, **SETTINGS)["choices"][0]
    assert result["finish_reason"] == "stop"
    return result["text"].strip()

def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]

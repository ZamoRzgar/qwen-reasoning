import hashlib
import json
from pathlib import Path

import llama_cpp

source = [json.loads(line) for line in Path("qwen_heldout_300.jsonl").read_text().splitlines()]
assert len(source) == len({row["prompt"] for row in source}) == 300
base = Path("/usr/share/ollama/.ollama/models")
manifest = (base / "manifests/registry.ollama.ai/library/mistral/7b").read_bytes()
digest = hashlib.sha256(manifest).hexdigest()
assert digest.startswith("6577803aa9a0")
layers = {layer["mediaType"].split(".")[-1]: layer["digest"] for layer in json.loads(manifest)["layers"]}
def blob(kind):
    return base / "blobs" / layers[kind].replace(":", "-")

settings = dict(temperature=0, repeat_penalty=1.1, max_tokens=None,
                stop=json.loads(blob("params").read_text())["stop"])
runtime = dict(n_ctx=2048, n_threads=6, n_threads_batch=8, n_gpu_layers=0)
metadata = dict(model="mistral:7b", model_id=digest[:12], digest="sha256:" + digest,
                weights_digest=layers["model"], llama_cpp_python=llama_cpp.__version__,
                runtime=runtime, generation=settings, chat_template="[INST] {prompt}[/INST]")
model = llama_cpp.Llama(model_path=str(blob("model")), verbose=False, **runtime)
with Path("mistral_heldout_300.jsonl").open("x") as output:
    for condition in ("based", "holding interviews", "hiring"):
        for row in source:
            if row["relation"] != condition:
                continue
            model.reset()
            result = model(metadata["chat_template"].format(prompt=row["prompt"]), **settings)["choices"][0]
            saved = {k: row[k] for k in ("set", "relation", "wording", "city", "prompt")}
            saved.update(metadata, answer=result["text"].strip(), finish=result["finish_reason"])
            print(json.dumps(saved), file=output, flush=True)

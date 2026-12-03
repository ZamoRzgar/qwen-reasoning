"""Patch the last prompt position at the output of block 14 (zero-based block 13)."""
import ctypes as C
import csv
import json
from pathlib import Path
from unittest.mock import patch

import llama_cpp
from llama_cpp import llama_cpp as api
import numpy as np

from qwen_followup_common import answer, load_model, read_rows

NODE = b"l_out-13"
ggml = C.CDLL(str(Path(llama_cpp.__file__).parent / "lib/libggml-base.so"))

class TensorHeader(C.Structure):
    # Prefix of struct ggml_tensor in the installed ggml.h.
    _fields_ = [("type", C.c_int), ("buffer", C.c_void_p), ("ne", C.c_int64 * 4),
                ("nb", C.c_size_t * 4)]

ggml.ggml_get_name.argtypes = [C.c_void_p]
ggml.ggml_get_name.restype = C.c_char_p
for function in (ggml.ggml_backend_tensor_get, ggml.ggml_backend_tensor_set):
    function.argtypes = [C.c_void_p, C.c_void_p, C.c_size_t, C.c_size_t]
    function.restype = None

class Probe:
    def __init__(self):
        self.callback = api.ggml_backend_sched_eval_callback(self.observe)
        self.armed = False
        self.error = None

    def arm(self, donor=None):
        self.donor = donor
        self.saved = None
        self.error = None
        self.armed = True

    def observe(self, tensor, ask, _):
        try:
            if ask:
                return self.armed and ggml.ggml_get_name(tensor) == NODE
            header = TensorHeader.from_address(tensor)
            width, tokens, x, y = header.ne
            assert header.type == 0 and width == 3584 and tokens > 1 and x == y == 1
            assert header.nb[0] == 4 and header.nb[1] == width * 4
            offset = (tokens - 1) * header.nb[1]
            self.saved = np.empty(width, dtype=np.float32)
            ggml.ggml_backend_tensor_get(tensor, self.saved.ctypes.data, offset, self.saved.nbytes)
            if self.donor is not None:
                ggml.ggml_backend_tensor_set(tensor, self.donor.ctypes.data, offset, self.donor.nbytes)
                readback = np.empty_like(self.saved)
                ggml.ggml_backend_tensor_get(tensor, readback.ctypes.data, offset, readback.nbytes)
                assert np.array_equal(readback, self.donor)
            self.armed = False
            return True
        except Exception as exc:
            self.error = exc
            return False

    def run(self, model, prompt, donor=None):
        self.arm(donor)
        result = answer(model, prompt)
        if self.error:
            raise self.error
        assert not self.armed and self.saved is not None
        return result

def main():
    probe = Probe()
    default_params = api.llama_context_default_params
    def hooked_params():
        params = default_params()
        params.cb_eval = probe.callback
        return params
    with patch.object(api, "llama_context_default_params", hooked_params):
        model = load_model()

    rows = [r for r in read_rows("qwen_heldout_300.jsonl") if r["relation"] == "holding interviews"]
    with open("qwen_heldout_pairs.csv") as file:
        groups = {int(r["set"]): r["pair_outcome"] for r in csv.DictReader(file) if r["evidence"] == "holding interviews"}
    vectors = {}
    with Path("qwen_patch_baselines.jsonl").open("x") as baseline:
        for row in rows:
            result = probe.run(model, row["prompt"])
            ident = (row["set"], row["wording"])
            vectors[ident] = probe.saved
            saved = dict(set=ident[0], wording=ident[1], group=groups[ident[0]], city=row["city"],
                         node=NODE.decode(), position="last prompt token", original=row["answer"], baseline=result)
            print(json.dumps(saved), file=baseline, flush=True)
    np.savez_compressed("qwen_interview_block14.npz", **{f"{i}_{w}":v for (i,w),v in vectors.items()})
    recorded = read_rows("qwen_patch_baselines.jsonl")
    # Exact equality is sufficient. Review any text differences for decision agreement before proceeding.
    if any(r["original"] != r["baseline"] for r in recorded):
        raise RuntimeError("Review baseline decision agreement before running patches")
    with Path("qwen_patched_interviews.jsonl").open("x") as output:
        for row, saved in zip(rows, recorded):
            opposite = "name-first" if row["wording"] == "employer-first" else "employer-first"
            donor = vectors[row["set"], opposite]
            own = vectors[row["set"], row["wording"]]
            result = probe.run(model, row["prompt"], donor)
            assert np.array_equal(own, probe.saved)
            cosine = float(np.dot(own, donor)/(np.linalg.norm(own)*np.linalg.norm(donor)))
            print(json.dumps(dict(**saved, donor=opposite, cosine=cosine, patched=result)),file=output,flush=True)

if __name__ == "__main__":
    main()

import json
from pathlib import Path

from qwen_followup_common import SETTINGS, answer, load_model, read_rows

model = load_model()
source = read_rows("qwen_heldout_300.jsonl")
assert len(source) == len({r["prompt"] for r in source}) == 300
instruction = "Give the city name, or say unknown if the facts are insufficient."
with Path("qwen_choice_600.jsonl").open("x") as output:
    for row in source:
        assert row["prompt"].endswith(instruction)
        stem = row["prompt"][:-len(instruction)]
        options = [row["city"], "cannot be determined"]
        for order, choices in [("city-first", options), ("unknown-first", options[::-1])]:
            prompt = stem + f'Select one of these two answers: "{choices[0]}" or "{choices[1]}". Reply with the selected answer.'
            saved = {k: row[k] for k in ("set", "relation", "wording", "city")}
            saved.update(model="qwen2:7b", generation=SETTINGS, order=order, prompt=prompt,
                         answer=answer(model, prompt))
            print(json.dumps(saved), file=output, flush=True)

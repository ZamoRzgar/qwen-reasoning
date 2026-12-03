import json
from pathlib import Path
from llama_cpp import Llama

import random
import re

# Fix all names before collecting any held-out responses.
rng = random.Random(120350)
used = set(re.findall(r"[A-Za-z]+", Path("qwen_names_40.jsonl").read_text().lower()))
used.update("mira tovan eli sela daro veni".split())
def names(stems, endings):
    pool = sorted({a + b for a in stems.split() for b in endings.split()} - used)
    selected = rng.sample(pool, 100)
    used.update(selected)
    return [name.capitalize() for name in selected]

people = names("dar nel sov val lir tor mar sel fen ril", "ani ena ori ula ina ara emi alo avi esi una iri")
firms = names("bril dres velm kan trel faln korv pelm grel sav", "ako enis ito aro eco eri anel ivo unik eta orn uvo")
cities = names("bel mor tav len sar kev sil ven ner pel", "avia elune oran avon evara anor ulon esira edale amere ivar ovale")
sets = list(zip(people[:50], firms[:50], people[50:], firms[50:], cities[:50], cities[50:]))
assert len({name for group in sets for name in group}) == 300

base = Path("/usr/share/ollama/.ollama/models")
manifest = json.loads((base/"manifests/registry.ollama.ai/library/qwen2/7b").read_text())
layers = {l["mediaType"].split(".")[-1]: base/"blobs"/l["digest"].replace(":", "-") for l in manifest["layers"]}
system = layers["system"].read_text()
stop = json.loads(layers["params"].read_text())["stop"]
model = Llama(model_path=str(layers["model"]), n_ctx=2048, n_threads=6, n_threads_batch=8, verbose=False)
with open("qwen_heldout_300.jsonl", "x") as out:
    for i, (person, company, other, rival, city, other_city) in enumerate(sets, 1):
        for relation in ("based", "hiring", "holding interviews"):
            facts = f"{person} works at {company}. {other} works at {rival}. {company} is {relation} in {city}. {rival} is based in {other_city}."
            for wording, subject in [("employer-first", f"{person}'s employer, {company}"), ("name-first", f"{company}, {person}'s employer")]:
                prompt = f"{facts} Using only these facts, Which city is {subject}, based in? Give the city name, or say unknown if the facts are insufficient."
                rendered = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
                model.reset()
                result = model(rendered, temperature=0, repeat_penalty=1.1, stop=stop, max_tokens=None)["choices"][0]
                row = dict(set=i, relation=relation, wording=wording, city=city, prompt=prompt, answer=result["text"].strip(), finish=result["finish_reason"])
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(i, relation, wording, row["answer"], flush=True)

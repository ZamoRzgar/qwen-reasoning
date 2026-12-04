import json
from pathlib import Path
from qwen_followup_common import SETTINGS, answer, load_model, read_rows

def missing_conditions():
    for path, phrase in [('qwen_heldout_300.jsonl','cannot be determined'), ('qwen_choice_600.jsonl','unknown')]:
        for r in read_rows(path):
            if 'order' in r:
                old, new = '"cannot be determined"', '"unknown"'
            else:
                old, new = 'say unknown if', 'say cannot be determined if'
            assert r['prompt'].count(old) == 1
            yield {**{k:r[k] for k in ('set','relation','wording','city')}, 'order':r.get('order','free'),
                   'phrase':phrase,'prompt':r['prompt'].replace(old,new)}

if __name__ == '__main__':
    records=list(missing_conditions())
    assert len(records)==len({r['prompt'] for r in records})==900
    with Path('qwen_matched_new_900.jsonl').open('x') as f:
        model=load_model()
        for r in records:
            print(json.dumps(dict(**r, model='qwen2:7b', generation=SETTINGS,answer=answer(model,r['prompt']))),file=f,flush=True)

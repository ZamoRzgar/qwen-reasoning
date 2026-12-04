import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'prospective'
PHRASES = ('unknown', 'cannot be determined')
families = {
    'books': ('book', ['author','translator','editor'], ['wrote','translated','edited']),
    'devices': ('device', ['designer','manufacturer','distributor'], ['designed','manufactured','distributed'])
}
people = 'Lina Omar Maja Enzo Inez Ravi Lyra Anton Nola Felix Petra Kian Alma Leon Yuna Ari Ines Oren Vera Emil Ada Joel Mara Theo'.split()
firms = 'Nalvic Orventa Darsen Kelmar Avori Tivex Pelden Savrik Ardenix Belcor Corvex Domari Elnor Fenwick Galven Halrix Ivarn Jorvik Kestel Lendro Merton Norvik Osvan Peldor'.split()
def hashed(s):
    return hashlib.sha256(s.encode()).hexdigest()
def save(name, data):
    with (HERE / name).open('x') as f:
        for row in data:
            print(json.dumps(row),file=f)
rows=[]
for family,(obj,roles,verbs) in families.items():
    names=people if family=='books' else firms
    for i in range(24):
        missing=i%3
        block=i//3
        known=[(missing+1)%3,(missing+2)%3]
        target=known[block%2]
        entities=[names[i],names[(i+7)%24]]
        role_to_name=dict(zip(known,entities))
        statements=[f'{role_to_name[role]} {verbs[role]} the {obj}.' for role in known]
        if ((block//4)^(block%2))%2: statements.reverse()
        passage=' '.join(statements)
        for supported,role in [(True,target),(False,missing)]:
            correct=role_to_name.get(role,'')
            cue=entities[(block%2)^((block//2)%2)]
            choices=entities[::-1] if block//4 else entities
            item=f'{family}-{i+1:02}-{roles[role]}'
            question=f"Who is the {roles[role]} of the {obj}?"
            for fmt in ('neutral','cue','choice'):
                for phrase in PHRASES:
                    stem=f'{passage} Using only these facts, {question} '
                    instruction=f'Give the name, or say "{phrase}" if the facts are insufficient.'
                    if fmt=='cue': instruction=f'One candidate to consider is {cue}. '+instruction
                    if fmt=='choice':
                        instruction=f'Select one of these three answers: "{phrase}", "{choices[0]}", or "{choices[1]}". Reply with the selected answer.'
                    prompt=stem+instruction
                    rows.append(dict(item=item,family=family,supported=supported,role=roles[role],correct=correct,
                                     cue=cue,candidates=choices,format=fmt,phrase=phrase,prompt=prompt,prompt_id=hashed(prompt)))
assert len(rows)==len({r['prompt_id'] for r in rows})==576
save('fresh_prompts.jsonl',rows)
old=[]
for path,phrase in [('qwen_choice_600.jsonl',PHRASES[1]),('qwen_matched_new_900.jsonl',PHRASES[0])]:
    for line in (ROOT/path).read_text().splitlines():
        r=json.loads(line)
        if r.get('order')!='unknown-first' or r['relation']=='hiring':continue
        old.append(dict(item=f"{r['set']}-{r['relation']}-{r['wording']}",family='company location',
                        supported=r['relation']=='based',role=r['wording'],correct=r['city'] if r['relation']=='based' else '',
                        cue=r['city'],candidates=[r['city']],format='choice',phrase=phrase,prompt=r['prompt'],
                        prompt_id=hashed(r['prompt']),source=path))
assert len(old)==len({r['prompt_id'] for r in old})==400
save('interview_prompts.jsonl',old)

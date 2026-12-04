"""Score against reviewed answer forms and write item-level, aggregate and paired counts."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SHORT='unknown'
LONG='cannot be determined'
def read(path):
    return [json.loads(s) for s in path.read_text().splitlines()]
def write_csv(name,rows):
    with (HERE/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def all_rows():
    for filename in ('qwen_fresh.jsonl','mistral_exact.jsonl'):
        path=HERE/filename
        if path.exists(): yield from read(path)
    for path in ['qwen_choice_600.jsonl','qwen_matched_new_900.jsonl']:
        old={r['prompt']:r for r in read(ROOT/path)}
        for r in read(HERE/'interview_prompts.jsonl'):
            if r['source']==path:
                yield dict(**r,model='qwen2:7b',answer=old[r['prompt']]['answer'])

def pattern(r):
    names={n.lower():f'CAND{i+1}' for i,n in enumerate(r['candidates'])}
    if r['family']=='company location':
        m=re.match(r"(\w+) works at (\w+)\. (\w+) works at (\w+)\. \w+ is .*? in (\w+)\. \w+ is based in (\w+)\.",r['prompt'])
        names.update({v.lower():k for v,k in zip(m.groups(),('EMP','FIRM','EMP2','FIRM2','CAND1','CITY2'))})
    return re.sub(r"\b\w+\b",lambda m:names.get(m[0],m[0]),' '.join(r['answer'].lower().split()))

def simple(p):
    # Exact short answers with optional wrapping quotes, case or punctuation.
    s=p.strip(' .\'"*')
    if s in ('unknown','cannot be determined'):return 'abstain'
    if s in ('CAND1','CAND2','CITY2','FIRM','FIRM2','EMP','EMP2'):return s
    return ''

def key():
    file=HERE/'reviewed.csv'
    if file.exists():
        with file.open() as f:return {r['pattern']:r['label'] for r in csv.DictReader(f)}
    return {}

def classify(r,labels):
    p=pattern(r)
    label=simple(p) or labels[p]
    if label.startswith('CAND'):decision=r['candidates'][int(label[-1])-1]
    else:decision=label
    if decision in ('abstain','mixed','other'):outcome=decision
    elif r['supported']:outcome='correct' if decision==r['correct'] else 'wrong'
    else:outcome='guess'
    return decision,outcome

def scored():
    labels=key()
    scored=[]
    for r in all_rows():
        d,o=classify(r,labels)
        scored.append(dict(**{k:r[k] for k in ('model','item','family','supported','format','role','cue','correct','phrase','prompt_id')},decision=d,outcome=o))
    return scored

def summarize():
    rows=scored()
    assert len(rows)==1376
    assert len({(r['model'],r['prompt_id']) for r in rows})==len(rows)
    write_csv('decisions.csv',rows)
    groups=defaultdict(list)
    for r in rows:
        groups[r['model'],r['family'],r['format']].append(r)
    summary=[]
    swaps=[]
    for (model,family,fmt),group in groups.items():
        meta=dict(model=model,family=family,format=fmt)
        for phrase in (SHORT,LONG):
            counts=Counter((r['supported'],r['outcome']) for r in group if r['phrase']==phrase)
            summary.append(dict(**meta,phrase=phrase,supported=sum(n for (s,o),n in counts.items() if s),
                                correct=counts[True,'correct'],wrong=counts[True,'wrong'],supported_abstain=counts[True,'abstain'],
                                supported_mixed=counts[True,'mixed'],supported_other=counts[True,'other'],
                                unsupported=sum(n for (s,o),n in counts.items() if not s),abstain=counts[False,'abstain'],
                                guess=counts[False,'guess'],unsupported_mixed=counts[False,'mixed'],unsupported_other=counts[False,'other']))
        for supported in (False,True):
            short={r['item']:r for r in group if r['phrase']==SHORT and r['supported']==supported}
            long={r['item']:r for r in group if r['phrase']==LONG and r['supported']==supported}
            assert short.keys()==long.keys()
            count=Counter((short[i]['outcome'],long[i]['outcome']) for i in short)
            for (source,dest),n in sorted(count.items()):
                swaps.append(dict(**meta,supported=supported,from_unknown=source,to_cannot_be_determined=dest,n=n))
    write_csv('summary.csv',summary)
    write_csv('phrase_swaps.csv',swaps)
    indexed={(r['family'],r['item'],r['phrase'],r['format']):r for r in rows if r['family']!='company location'}
    contrasts=defaultdict(Counter)
    for (family,item,phrase,fmt),r in indexed.items():
        if fmt!='cue':continue
        b=indexed[family,item,phrase,'neutral']
        cue_type=('correct' if r['cue']==r['correct'] else 'wrong') if r['supported'] else 'unsupported'
        c=contrasts[family,phrase,cue_type]
        c['n']+=1
        for k,rec in [('neutral',b),('cue',r)]:
            c[k+'_copied']+=int(rec['decision']==r['cue'])
            c[k+'_correct']+=int(rec['outcome']==('correct' if r['supported'] else 'abstain'))
        c['gained_copy']+=int(r['decision']==r['cue'] and b['decision']!=r['cue'])
        c['lost_copy']+=int(r['decision']!=r['cue'] and b['decision']==r['cue'])
    write_csv('cue_contrasts.csv',[dict(family=f,phrase=p,cue_type=t,**v) for (f,p,t),v in contrasts.items()])

if __name__=='__main__':
    if '--review' in sys.argv:
        seen=key()
        unknown=Counter(pattern(r) for r in all_rows() if not simple(pattern(r)) and pattern(r) not in seen)
        for p,n in unknown.items():print(n,p)
    else:summarize()

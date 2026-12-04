"""Tabulate the matched design with semantically reviewed answer patterns."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

def records():
    for path, phrase in [('qwen_heldout_300.jsonl','unknown'),('qwen_choice_600.jsonl','cannot be determined'),('qwen_matched_new_900.jsonl',None)]:
        for line in Path(path).read_text().splitlines():
            row=json.loads(line)
            yield dict(**{k:row[k] for k in ('set','relation','wording','city','prompt','answer')},
                       phrase=row.get('phrase',phrase),order=row.get('order','free'),source=path)

def normalized(row):
    match=re.match(r"(\w+) works at (\w+)\. (\w+) works at (\w+)\. \w+ is .*? in (\w+)\. \w+ is based in (\w+)\.",row['prompt'])
    names=dict(zip((v.lower() for v in match.groups()),['PERSON','COMPANY','PERSON2','COMPANY2','CITY','CITY2']))
    return re.sub(r'\b\w+\b',lambda m:names.get(m[0],m[0]),' '.join(row['answer'].lower().split()))

def write_csv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def summarize():
    with open('qwen_matched_answer_key.csv') as f:
        key={r['pattern']:r['decision'] for r in csv.DictReader(f)}
    rows=list(records())
    assert len(rows)==len({r['prompt'] for r in rows})==1800
    assert len({(r['set'],r['relation'],r['wording'],r['order'],r['phrase']) for r in rows})==1800
    for r in rows:
        r['decision']=key[normalized(r)]
        assert r['decision'] in ('city','abstain','other','mixed')
    write_csv('qwen_matched_decisions.csv',[
        {k:r[k] for k in ('set','relation','wording','city','phrase','order','source','decision')} for r in rows])
    decisions={(r['set'],r['relation'],r['phrase'],r['order'],r['wording']):r['decision'] for r in rows}
    summary=[]
    for ev in ('based','hiring','holding interviews'):
        correct='city' if ev=='based' else 'abstain'
        for order in ('free','city-first','unknown-first'):
            for phrase in ('unknown','cannot be determined'):
                a,b=zip(*[[decisions[i,ev,phrase,order,w] for w in ('employer-first','name-first')] for i in range(1,51)])
                c=Counter((x==correct,y==correct) for x,y in zip(a,b))
                summary.append(dict(relation=ev,order=order,phrase=phrase,employer_correct=a.count(correct),
                                    name_correct=b.count(correct),both_correct=c[True,True],both_wrong=c[False,False],
                                    name_fixed=c[False,True],name_broke=c[True,False],mixed=(a+b).count('mixed'),other=(a+b).count('other')))
    write_csv('qwen_matched_summary.csv',summary)
    return summary

if __name__=='__main__':
    for row in summarize(): print(row)

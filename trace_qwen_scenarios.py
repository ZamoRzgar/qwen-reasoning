import csv,json,collections
from pathlib import Path
def csvrows(path):return list(csv.DictReader(open(path)))
free={(r['set'],r['evidence']):r for r in csvrows('qwen_heldout_pairs.csv')}
cho={(r['set'],r['relation'],r['order']):r for r in csvrows('qwen_choice_pairs.csv')}
prompts={str(r['set']):r['prompt'] for r in map(json.loads,Path('qwen_heldout_300.jsonl').read_text().splitlines())}
rows=[]
for (i,ev),r in free.items():
 city=r['city']
 co=prompts[i].split(' works at ')[1].split('.')[0]
 def label(d): return 'city' if d==city else ('abstain' if d=='unknown' else 'other:'+d)
 entry=dict(set=i,company=co,relation=ev,city=city)
 scores=[]
 for o in ('free','city-first','unknown-first'):
    ds=[r[w+'_decision'] if o=='free' else cho[i,ev,o][w] for w in ('employer_first','name_first')]
    scores.append(int(ds[1]=='unknown')-int(ds[0]=='unknown'))
    entry.update({o+'_'+w:label(d) for w,d in zip(('employer','name'),ds)})
 for w in ('employer','name'):entry['order_change_'+w]=entry['city-first_'+w]+' -> '+entry['unknown-first_'+w]
 for k,s in zip(('free','city_first','abstention_first'),scores):entry[k+'_name_abstention_advantage']=s
 entry['free_to_city_first_change']=scores[1]-scores[0]
 rows.append(entry)
with open('qwen_scenario_trace.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
h=[r for r in rows if r['relation']=='hiring']
for d in (-2,-1,0,1,2):
 print(d,[r['set'] for r in h if r['free_to_city_first_change']==d])
for ev in ('based','hiring','holding interviews'):
 for w in ('employer','name'):
  print(ev,w,collections.Counter(r['order_change_'+w].split(':')[0] if 'other:' in r['order_change_'+w] else r['order_change_'+w] for r in rows if r['relation']==ev))

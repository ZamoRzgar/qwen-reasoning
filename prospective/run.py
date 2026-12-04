import fcntl
import hashlib
import json
from pathlib import Path
import sys

import llama_cpp
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from qwen_followup_common import BASE, SYSTEM, read_rows

def run(tag, prompts_file, output_name):
    manifest=(BASE/'manifests/registry.ollama.ai/library'/tag/'7b').read_bytes()
    layers={r['mediaType'].split('.')[-1]:r['digest'] for r in json.loads(manifest)['layers']}
    def blob(k): return BASE/'blobs'/layers[k].replace(':','-')
    digest='sha256:'+hashlib.sha256(manifest).hexdigest()
    settings=dict(temperature=0,repeat_penalty=1.1,max_tokens=None,stop=json.loads(blob('params').read_text())['stop'])
    runtime=dict(n_ctx=2048,n_threads=6,n_threads_batch=8,n_gpu_layers=0)
    template=('<|im_start|>system\n'+SYSTEM+'<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n'
              if tag=='qwen2' else '[INST] {prompt}[/INST]')
    model_info=dict(model=tag+':7b',digest=digest,weights_digest=layers['model'],runtime=runtime,
                    generation=settings,chat_template=template,llama_cpp_python=llama_cpp.__version__)
    prompts=read_rows(HERE/prompts_file)
    prompt_set={r['prompt'] for r in prompts}
    with (HERE/output_name).open('a+') as out:
        fcntl.flock(out,fcntl.LOCK_EX|fcntl.LOCK_NB)
        out.seek(0)
        finished={json.loads(line)['prompt'] for line in out}
        cached={}
        for path in ROOT.glob('*.jsonl'):
            if not path.name.startswith('mistral' if tag=='mistral' else 'qwen'):continue
            for row in read_rows(path):
                if row.get('prompt') in prompt_set and 'answer' in row:
                    if row.get('digest',digest)==digest and row.get('generation',settings)==settings:
                        cached[row['prompt']]=(row['answer'],path.name)
        print(tag,len(prompts),'already complete',len(finished),'exact hits',len(cached),flush=True)
        model=None
        for r in prompts:
            p=r['prompt']
            if p in finished:continue
            if p in cached: result,source=cached[p]
            else:
                if model is None:model=llama_cpp.Llama(model_path=str(blob('model')),verbose=False,**runtime)
                model.reset()
                choice=model(template.format(prompt=p),**settings)['choices'][0]
                assert choice['finish_reason']=='stop'
                result,source=choice['text'].strip(),'new'
            print(json.dumps(dict(**model_info,**r,answer=result,origin=source)),file=out,flush=True)
            finished.add(p)
        assert finished==prompt_set

if __name__=='__main__':
    for line in (HERE/'frozen.sha256').read_text().splitlines():
        digest,path=line.split()
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    run('qwen2','fresh_prompts.jsonl','qwen_fresh.jsonl')
    run('mistral','interview_prompts.jsonl','mistral_exact.jsonl')

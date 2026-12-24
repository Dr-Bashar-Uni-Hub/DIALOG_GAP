import json, hashlib, os, time
from pathlib import Path
from pipeline import prepare, score, metrics
import numpy as np
MODELS=['Qwen/Qwen2.5-3B-Instruct','meta-llama/Llama-3.2-3B-Instruct','mistralai/Mistral-7B-Instruct-v0.3']
def freeze_data(root):
 from huggingface_hub import HfApi
 root=Path(root); root.mkdir(parents=True,exist_ok=True)
 p=root/'tasks.json'
 if not p.exists():
  revisions={r:HfApi().dataset_info(r).sha for r in ['openai/gsm8k','allenai/ai2_arc']}
  prepare(revisions,p)
 return p

def run(root, repo, limit=50):
 import torch, transformers
 from huggingface_hub import HfApi
 from transformers import AutoTokenizer, AutoModelForCausalLM
 root=Path(root); p=freeze_data(root); tasks=json.loads(p.read_text()); tasks=[t for t in tasks if t['partition']=='pilot']; tasks=[t for r in sorted({t['repo'] for t in tasks}) for t in [x for x in tasks if x['repo']==r][:limit]]
 assert torch.cuda.is_available(), 'GPU required'
 folder=root/repo.replace('/','__'); folder.mkdir(exist_ok=True); cfg=folder/'config.json'; raw=folder/'responses.jsonl'
 config=json.loads(cfg.read_text()) if cfg.exists() else dict(repo=repo,revision=HfApi().model_info(repo).sha,task_sha=hashlib.sha256(p.read_bytes()).hexdigest(),max_new_tokens=512,torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(0),decoding='greedy')
 assert config['task_sha']==hashlib.sha256(p.read_bytes()).hexdigest()
 assert config['torch']==torch.__version__ and config['transformers']==transformers.__version__ and config['gpu']==torch.cuda.get_device_name(0), 'Resume environment differs'
 cfg.write_text(json.dumps(config,indent=2)); tok=AutoTokenizer.from_pretrained(repo,revision=config['revision']); model=AutoModelForCausalLM.from_pretrained(repo,revision=config['revision'],torch_dtype=torch.float16,device_map='auto').eval()
 done={(r['task_hash'],r['history']) for r in map(json.loads,raw.read_text().splitlines())} if raw.exists() else set()
 with raw.open('a') as f:
  for t in tasks:
   for h,msg in enumerate(t['histories']):
    if (t['task_hash'],h) in done: continue
    prompt=tok.apply_chat_template(msg,tokenize=False,add_generation_prompt=True); inp=tok(prompt,return_tensors='pt',add_special_tokens=False).to(model.device); start=time.monotonic()
    with torch.inference_mode(): out=model.generate(**inp,do_sample=False,max_new_tokens=config['max_new_tokens'],pad_token_id=tok.eos_token_id)
    ids=out[0,inp.input_ids.shape[1]:]; response=tok.decode(ids,skip_special_tokens=True); label=score(response,t['gold'],t['kind']); record=dict(task_hash=t['task_hash'],dataset=t['repo'],history=h,prompt=prompt,response=response,label=label,input_tokens=int(inp.input_ids.shape[1]),output_tokens=len(ids),seconds=time.monotonic()-start,hit_token_limit=len(ids)==config['max_new_tokens']); f.write(json.dumps(record)+'\n'); f.flush(); os.fsync(f.fileno())
 del model; torch.cuda.empty_cache()

def analyze(root):
 root=Path(root); result={}
 for f in root.glob('*/responses.jsonl'):
  rows=list(map(json.loads,f.read_text().splitlines())); report={}
  for dataset in sorted({r['dataset'] for r in rows}):
   groups={}
   for r in rows:
    if r['dataset']==dataset: groups.setdefault(r['task_hash'],{})[r['history']]=r['label']
   full=[v for v in groups.values() if set(v)==set(range(8))]; x=np.array([[int(v[i]==1) for i in range(8)] for v in full]); upper=np.array([[int(v[i]!=0) for i in range(8)] for v in full]); report[dataset]=dict(complete=len(full),incomplete=len(groups)-len(full),ambiguous=sum(v is None for g in groups.values() for v in g.values()),strict=metrics(x) if len(full) else None,optimistic_sensitivity=metrics(upper) if len(full) else None)
  result[f.parent.name]=report
 (root/'pilot_metrics.json').write_text(json.dumps(result,indent=2)); return result

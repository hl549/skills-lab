#!/usr/bin/env python3
"""Generate a topic/language-configured digest with content-keyed checkpoints."""
import argparse,datetime,hashlib,json,os,pathlib,sys
from net import http_json
from records import record_key,load_pool,atomic_json

def signature(paper,topic,language,base,model):
    return hashlib.sha256(json.dumps([paper,topic,language,base,model],sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def summarize(paper,topic,language,base,model):
    abstract=(paper.get('abstract') or '')[:2500]
    prompt=(f'Write a concise research digest entry in {language} for topic {topic}. '
            'Use only the supplied title/abstract. State the question, methods/results and relevance '
            'only when supported. If abstract missing, describe title-level subject only and mark unknown results. '
            'Do not invent numbers, novelty, causal claims or source details.\n'
            +json.dumps({'title':paper.get('title'),'journal':paper.get('journal'),'abstract':abstract},ensure_ascii=False))
    response=http_json(base.rstrip('/')+'/chat/completions',payload={'model':model,'messages':[{'role':'user','content':prompt}],'temperature':0.3,'max_tokens':3500})
    result=response['choices'][0]['message']['content']
    if not isinstance(result,str) or not result.strip():raise ValueError('empty model content')
    return result.strip()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--filtered',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--topic',required=True);ap.add_argument('--language',default='Simplified Chinese');ap.add_argument('--max',type=int,default=20)
    args=ap.parse_args()
    base=os.environ.get('LMSTUDIO_BASE','http://127.0.0.1:1234/v1');model=os.environ.get('LMSTUDIO_MODEL')
    if not model:ap.error('set LMSTUDIO_MODEL to the inspected model ID')
    if args.max<1:ap.error('--max must be positive')
    dest=pathlib.Path(args.out)
    if dest.suffix.lower()!='.md':ap.error('output must end in .md')
    checkpoint=dest.with_suffix('.json')
    if pathlib.Path(args.filtered).resolve() in (dest.resolve(),checkpoint.resolve()):ap.error('output/checkpoint must differ from input')
    papers=load_pool(args.filtered)[:args.max];keys=[record_key(p) for p in papers]
    if len(keys)!=len(set(keys)):raise ValueError('duplicate paper keys')
    cached={}
    if checkpoint.exists():cached={e['id']:e for e in json.loads(checkpoint.read_text())['entries']}
    entries=[]
    for p in papers:
        key=record_key(p);fingerprint=signature(p,args.topic,args.language,base,model);old=cached.get(key)
        item={'id':key,'doi':p.get('doi'),'title':p.get('title',''),'url':p.get('url',''),'journal':p.get('journal',''),'score':p.get('score'),'input_sha256':fingerprint,'evidence_base':'abstract-only' if p.get('abstract') else 'metadata-only','coverage':{'abstract_chars':[0,min(2500,len(p.get('abstract') or ''))]}}
        if old and old.get('input_sha256')==fingerprint and old.get('status')=='draft':item.update(summary=old['summary'],status='draft')
        else:
            try:item.update(summary=summarize(p,args.topic,args.language,base,model),status='draft')
            except (RuntimeError,ValueError,KeyError,IndexError,TypeError) as exc:item.update(summary='',status='error',error=str(exc))
        entries.append(item)
        atomic_json(checkpoint,{'entries':entries,'model':model,'topic':args.topic,'language':args.language})
    date=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    lines=[f'# {args.topic} · {date}',f'Language: {args.language}. Draft summaries require source review.','']
    for i,e in enumerate(entries,1):
        lines.extend([f"## {i}. {e['title']}",e['summary'] if e['status']=='draft' else 'Summary unavailable: '+e['error'],e['url'],f"Evidence: {e['evidence_base']}; coverage: {e['coverage']}",''])
    dest.parent.mkdir(parents=True,exist_ok=True);content='\n'.join(lines)+'\n';temp=dest.with_name(dest.name+'.pending');temp.write_text(content,encoding='utf-8');os.replace(temp,dest)
    if dest.read_text(encoding='utf-8')!=content:raise RuntimeError('digest readback failed')
    errors=sum(e['status']=='error' for e in entries)
    print(json.dumps({'status':'incomplete' if errors else 'draft-needs-source-review','records':len(entries),'errors':errors}))
    return 2 if errors else 0
if __name__=='__main__':raise SystemExit(main())

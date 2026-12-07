#!/usr/bin/env python3
"""Validate review JSON; 0 complete, 1 failed, 2 incomplete/invalid."""
import argparse, hashlib, json, re
from pathlib import Path

def exact(obj,keys):
    if not isinstance(obj,dict) or set(obj)!=set(keys): raise ValueError('unknown/missing keys: '+str(keys))

def validate(d):
    exact(d,['artifact_sha256','required_checks','checks','findings','summary','verdict'])
    if not isinstance(d['artifact_sha256'],str) or not re.fullmatch('[0-9a-f]{64}',d['artifact_sha256']):raise ValueError('invalid hash')
    ids=d['required_checks']
    if not isinstance(ids,list) or not ids or any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids):raise ValueError('invalid check scope')
    if not isinstance(d['checks'],list) or not isinstance(d['findings'],list) or not isinstance(d['summary'],str):raise ValueError('invalid types')
    actual=[]; failed=False; incomplete=False
    for c in d['checks']:
        exact(c,['id','status','evidence'])
        if not all(isinstance(v,str) and v.strip() for v in c.values()):raise ValueError('empty check evidence')
        if c['status'] not in ('pass','fail','incomplete'):raise ValueError('invalid check status')
        actual.append(c['id']);failed |= c['status']=='fail';incomplete |= c['status']=='incomplete'
    if len(actual)!=len(set(actual)) or set(actual)!=set(ids):raise ValueError('missing/duplicate/extra checks')
    seen=set()
    for f in d['findings']:
        exact(f,['id','kind','severity','status','claim','source','location','detail'])
        if not all(isinstance(v,str) for v in f.values()) or not all(f[k].strip() for k in ('id','claim','detail','location','source')):raise ValueError('invalid finding')
        if f['id'] in seen:raise ValueError('duplicate finding')
        seen.add(f['id'])
        if f['kind'] not in ('factual','identity','visual','coverage','suggestion') or f['severity'] not in ('blocking','advisory') or f['status'] not in ('open','resolved','unverified'):raise ValueError('invalid finding enum')
        failed |= f['status']=='open' and f['severity']=='blocking';incomplete |= f['status']=='unverified'
    verdict='failed' if failed else 'incomplete' if incomplete else 'complete'
    if d['verdict']!=verdict:raise ValueError('verdict contradicts checks/findings')
    return verdict

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('review');ap.add_argument('--artifact');args=ap.parse_args()
    try:
        data=json.loads(Path(args.review).read_text(encoding='utf-8'));verdict=validate(data)
        if args.artifact and hashlib.sha256(Path(args.artifact).read_bytes()).hexdigest()!=data['artifact_sha256']:raise ValueError('artifact changed after review')
        print(json.dumps({'verdict':verdict}));return {'complete':0,'failed':1,'incomplete':2}[verdict]
    except (ValueError,TypeError,OSError) as exc:print(json.dumps({'verdict':'incomplete','error':str(exc)}));return 2
if __name__=='__main__':raise SystemExit(main())

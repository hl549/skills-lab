#!/usr/bin/env python3
"""Identity-checked abstract recovery. Stdlib only; errors persist per record.
Exit 0: all abstracts present; 2: unresolved/error records remain.
"""
import argparse, html, json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from net import http_json
from records import norm_doi, record_key, load_pool, atomic_json

def inv_to_text(inv):
    words={pos: word for word, positions in (inv or {}).items() for pos in positions}
    return ' '.join(words[pos] for pos in sorted(words))

def title_key(s):
    return ' '.join(re.findall(r'\w+',html.unescape(re.sub(r'<[^>]+>',' ',s or '')).casefold()))

def matches(record, candidate):
    # Strict match deliberately defers alternate-title/transliteration cases.
    return bool(norm_doi(record.get('doi')) and title_key(record.get('title') or record.get('display_name')) and
                norm_doi(record.get('doi'))==norm_doi(candidate.get('doi')) and
                title_key(record.get('title') or record.get('display_name'))==title_key(candidate.get('title')))

def stub(record):
    return (record.get('abstract') or '').strip().lower() in ('','not stated','n/a','abstract not in indexed sources')

def s2_batch(dois):
    out={}
    for i in range(0,len(dois),100):
        batch=dois[i:i+100]
        rows=http_json('https://api.semanticscholar.org/graph/v1/paper/batch?fields=abstract,externalIds,title',payload={'ids':['DOI:'+norm_doi(d) for d in batch]})
        if not isinstance(rows,list) or len(rows)!=len(batch): raise ValueError('S2 batch shape/length mismatch')
        for wanted,row in zip(batch,rows):
            if row:
                out[norm_doi(wanted)]={'doi':(row.get('externalIds') or {}).get('DOI'),'title':row.get('title'),'abstract':row.get('abstract')}
    return out

def openalex(doi):
    row=http_json('https://api.openalex.org/works/'+quote('https://doi.org/'+doi,safe=''))
    return {'doi':row.get('doi'),'title':row.get('display_name'),'abstract':inv_to_text(row.get('abstract_inverted_index'))}

def crossref(doi):
    row=http_json('https://api.crossref.org/works/'+quote(doi,safe=''))['message']
    return {'doi':row.get('DOI'),'title':(row.get('title') or [''])[0], 'abstract':html.unescape(re.sub(r'<[^>]+>',' ',row.get('abstract') or '')).strip()}

def s2_single(doi):
    row=http_json('https://api.semanticscholar.org/graph/v1/paper/'+quote('DOI:'+doi,safe='')+'?fields=abstract,title,externalIds')
    return {'doi':(row.get('externalIds') or {}).get('DOI'),'title':row.get('title'),'abstract':row.get('abstract')}

def adopt(record,candidate,source):
    status='absent'
    if candidate and candidate.get('abstract'):
        if matches(record,candidate):
            record.update(abstract=candidate['abstract'].strip(),abstract_source=source,abstract_verified=True,abstract_status='present',retrieved_at=datetime.now(timezone.utc).isoformat())
            status='accepted'
        else: status='identity-mismatch'
    record.setdefault('abstract_attempts',[]).append({'source':source,'status':status})
    return status=='accepted'

def local_candidate(row):
    """Reconstruct saved OpenAlex records without mutating the source record."""
    candidate = dict(row)
    candidate['title'] = row.get('title') or row.get('display_name')
    if stub(candidate) and row.get('abstract_inverted_index'):
        text = inv_to_text(row['abstract_inverted_index'])
        candidate['abstract'] = re.sub(r'^Abstract\b\s*', '', text).strip()
    return candidate

def recover(pool,local=(),checkpoint=None):
    local_by_doi={}
    for row in local: local_by_doi.setdefault(norm_doi(row.get('doi')),[]).append(row)
    for row in pool:
        if not stub(row): continue
        row['abstract_attempts']=[]
        doi=norm_doi(row.get('doi'))
        if not doi:
            row['abstract_status']='missing-identifier'; continue
        # The input record itself may contain a saved inverted index.
        candidates = ([dict(row)] if row.get('abstract_inverted_index') else []) + local_by_doi.get(doi,[])
        for candidate in candidates:
            source = 'local-openalex' if stub(candidate) and candidate.get('abstract_inverted_index') else 'local-pool'
            try:
                if adopt(row,local_candidate(candidate),source): break
            except (AttributeError,TypeError,ValueError) as exc:
                row['abstract_attempts'].append({'source':source,'status':'error','error':str(exc)})
        if not stub(row): continue
        for source,fetch in [('openalex',openalex),('crossref',crossref)]:
            try:
                if adopt(row,fetch(doi),source): break
            except (RuntimeError,ValueError,KeyError) as exc:
                row['abstract_attempts'].append({'source':source,'status':'error','error':str(exc)})
        if checkpoint: checkpoint(pool)
    pending=[row for row in pool if stub(row) and norm_doi(row.get('doi'))]
    try:
        batch=s2_batch([norm_doi(row['doi']) for row in pending]) if pending else {}
    except (RuntimeError,ValueError,KeyError) as exc:
        batch={}
        for row in pending: row['abstract_attempts'].append({'source':'s2-batch','status':'error','error':str(exc)})
    for row in pending:
        doi=norm_doi(row['doi'])
        if adopt(row,batch.get(doi),'s2-batch'): continue
        try: adopt(row,s2_single(doi),'s2-single')
        except (RuntimeError,ValueError,KeyError) as exc:
            row['abstract_attempts'].append({'source':'s2-single','status':'error','error':str(exc)})
        if stub(row):
            states={a['status'] for a in row['abstract_attempts']}
            row['abstract_status']='retrieval-error' if 'error' in states else 'identity-mismatch' if 'identity-mismatch' in states else 'absent'
        if checkpoint: checkpoint(pool)
    return pool

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pool');ap.add_argument('--out',required=True);ap.add_argument('--local-dir')
    args=ap.parse_args()
    if Path(args.pool).resolve()==Path(args.out).resolve(): ap.error('output must differ from input')
    pool=load_pool(args.pool); keys=[record_key(r) for r in pool]
    if len(keys)!=len(set(keys)): ap.error('deduplicate input first')
    # Resume only matching unchanged records from this explicit output.
    if Path(args.out).exists():
        previous={record_key(r):r for r in load_pool(args.out)}
        for row in pool:
            old=previous.get(record_key(row))
            if stub(row) and old and matches(row,old) and not stub(old):
                row.update({k:v for k,v in old.items() if k.startswith('abstract') or k=='retrieved_at'})
    local=[]
    if args.local_dir:
        for path in Path(args.local_dir).glob('*.json'):
            if path.name.endswith(('candidates.json','combined.json')): local.extend(load_pool(path))
    recover(pool,local,lambda data:atomic_json(args.out,data));atomic_json(args.out,pool)
    unresolved=[record_key(r) for r in pool if stub(r)]
    print(json.dumps({'status':'incomplete' if unresolved else 'complete','total':len(pool),'unresolved':unresolved}))
    return 2 if unresolved else 0
if __name__=='__main__': raise SystemExit(main())

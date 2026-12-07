#!/usr/bin/env python3
"""Bounded HTTP GET with status/content validation and atomic output."""
import argparse, hashlib, json, os, tempfile, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

def valid(status,body,content_type,expected='',pdf=False):
    if status!=200:return False
    if pdf:return body.startswith(b'%PDF') and ('pdf' in content_type.lower() or 'octet-stream' in content_type.lower())
    text=body.decode('utf-8','replace').casefold()
    return bool(expected and expected.casefold() in text and not any(x in text[:4000] for x in ('<title>just a moment','<title>access denied','<title>attention required')))

def fetch(url,out,expected='',pdf=False,timeout=20):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'skill-retrieval/2'}),timeout=timeout) as r:
                body=r.read(); status=r.status;mime=r.headers.get('Content-Type','');final=r.geturl()
            if not valid(status,body,mime,expected,pdf):raise ValueError('response is not expected content')
            p=Path(out);p.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp=tempfile.mkstemp(dir=p.parent,prefix=p.name+'.')
            try:
                with os.fdopen(fd,'wb') as f:f.write(body)
                os.replace(tmp,p)
            finally:
                if os.path.exists(tmp):os.unlink(tmp)
            assert p.read_bytes()==body
            return {'status':status,'url':url,'final_url':final,'content_type':mime,'sha256':hashlib.sha256(body).hexdigest(),'retrieved_at':datetime.now(timezone.utc).isoformat(),'identity_review':'required'}
        except urllib.error.HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==2:raise
            delay=exc.headers.get('Retry-After','')
            if delay.isdigit() and int(delay)>60:raise RuntimeError('retry later per Retry-After') from None
            time.sleep(int(delay) if delay.isdigit() else 2**attempt)
    raise RuntimeError('retrieval incomplete')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('url');ap.add_argument('--out',required=True);g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--expect');g.add_argument('--pdf',action='store_true');a=ap.parse_args()
    try:print(json.dumps(fetch(a.url,a.out,a.expect or '',a.pdf)))
    except (OSError,ValueError,RuntimeError) as e:print(json.dumps({'status':'incomplete','error':str(e)}));raise SystemExit(1)

#!/usr/bin/env python3
"""Read-only SQLite snapshot/export. Immutable runs retain deletions and edits."""
import argparse, base64, datetime as dt, hashlib, json, os, pathlib, shutil, sqlite3, sys, tempfile

def value(v):
    return {"sqlite_blob_base64": base64.b64encode(v).decode()} if isinstance(v,bytes) else v

def encode(row):
    return json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(",",":"))

def quote(name):
    return '"'+name.replace('"','""')+'"'

def records(db):
    tables = sorted(r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))
    if not {'sessions','messages'} <= set(tables):
        raise ValueError('expected sessions/messages schema; inspect this database before activation')
    for table in tables:
        columns=[r[1] for r in db.execute('PRAGMA table_info('+quote(table)+')')]
        rows=[encode({'table':table,'row':dict(zip(columns,map(value,row)))}) for row in db.execute('SELECT * FROM '+quote(table))]
        for row in sorted(rows): yield row+'\n'

def archive(source,out,identity):
    source=pathlib.Path(source).resolve(strict=True); out=pathlib.Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    stage=pathlib.Path(tempfile.mkdtemp(prefix='.pending-',dir=out))
    try:
        src=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True,timeout=15)
        snap=sqlite3.connect(stage/'snapshot.sqlite')
        try: src.backup(snap)
        finally: src.close()
        if snap.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise ValueError('snapshot integrity check failed')
        rows=list(records(snap)); snap.close()
        payload=''.join(rows).encode('utf-8'); digest=hashlib.sha256(payload).hexdigest()
        key=hashlib.sha256(identity.encode()).hexdigest()[:16]
        dest=out/(key+'-'+digest)
        if dest.exists():
            manifest=json.loads((dest/'manifest.json').read_text())
            if manifest['source_identity']!=identity or hashlib.sha256((dest/'conversations.jsonl').read_bytes()).hexdigest()!=digest:
                raise ValueError('existing archive integrity/identity mismatch')
            if hashlib.sha256((dest/'snapshot.sqlite').read_bytes()).hexdigest()!=manifest['snapshot_sha256']:
                raise ValueError('existing snapshot corrupted')
            return None
        (stage/'conversations.jsonl').write_bytes(payload)
        # Re-open both formats and compare full rows, not just IDs/counts.
        check=sqlite3.connect((stage/'snapshot.sqlite').as_uri()+'?mode=ro',uri=True)
        try:
            if list(records(check))!=rows: raise ValueError('snapshot row readback mismatch')
        finally: check.close()
        decoded=[json.loads(line) for line in (stage/'conversations.jsonl').read_text().splitlines()]
        if [encode(row)+'\n' for row in decoded]!=rows: raise ValueError('JSON readback mismatch')
        counts={}
        for row in decoded:counts[row['table']]=counts.get(row['table'],0)+1
        manifest={'source_identity':identity,'source_path':str(source),'captured_at':dt.datetime.now(dt.timezone.utc).isoformat(),'rows':counts,'records_sha256':digest,'snapshot_sha256':hashlib.sha256((stage/'snapshot.sqlite').read_bytes()).hexdigest(),'encoding':'SQLite BLOBs use sqlite_blob_base64; NULL retained','scope':'all user tables; no source deletion'}
        (stage/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        if json.loads((stage/'manifest.json').read_text())!=manifest:raise ValueError('manifest readback mismatch')
        os.replace(stage,dest)
        return dest
    finally:
        if stage.exists():shutil.rmtree(stage)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--db',required=True);ap.add_argument('--out',required=True);ap.add_argument('--source-id',required=True,help='stable profile/database identity; do not reuse for unrelated databases')
    args=ap.parse_args()
    try:
        result=archive(args.db,args.out,args.source_id)
        if result:print(result)
    except Exception as e:
        print(type(e).__name__+': '+str(e),file=sys.stderr);sys.exit(1)

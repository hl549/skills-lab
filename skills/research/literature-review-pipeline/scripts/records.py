"""Stable paper keys and atomic UTF-8 checkpoints. Python 3.10+, stdlib only."""
import json, os, re, tempfile
from pathlib import Path
from urllib.parse import unquote

def norm_doi(value):
    value = unquote(str(value or '')).strip()
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', value, flags=re.I).lower()

def record_key(record):
    doi = norm_doi(record.get('doi'))
    if doi: return 'doi:' + doi
    pid = str(record.get('id') or record.get('url') or '').strip()
    if not pid: raise ValueError('record needs DOI, provider id or URL')
    if re.match(r'^10\.\d{4,9}/', norm_doi(pid), re.I): return 'doi:' + norm_doi(pid)
    return pid

def load_pool(path):
    with open(path, encoding='utf-8') as f: data=json.load(f)
    if isinstance(data, list): return data
    if isinstance(data, dict):
        for key in ('kept','results','papers','works'):
            if key in data and isinstance(data[key],list): return data[key]
    raise ValueError('expected a list or an explicit kept/results/papers/works list')

def atomic_json(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd, tmp=tempfile.mkstemp(prefix=path.name+'.', dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n')
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    with path.open(encoding='utf-8') as f:
        if json.load(f)!=data: raise RuntimeError('checkpoint readback differs')


def checkpoint_guard(output, fingerprint_data):
    """Reject stale/legacy checkpoints; keep a provenance sidecar beside the output."""
    import hashlib
    path=Path(output);meta=path.with_name(path.name+'.meta.json')
    digest=hashlib.sha256(json.dumps(fingerprint_data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if path.exists():
        if not meta.exists() or json.loads(meta.read_text()).get('input_sha256')!=digest:
            raise ValueError('checkpoint inputs/prompt/model changed or provenance absent; use a new output')
    atomic_json(meta,{'input_sha256':digest})

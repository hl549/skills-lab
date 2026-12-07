"""Provider authentication and bounded JSON retrieval; never suppress HTTP errors."""
import json, os, time, urllib.request, urllib.error
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

def authorized_url(url):
    parts=urlsplit(url)
    if parts.hostname=='api.openalex.org' and os.environ.get('OPENALEX_API_KEY'):
        query=dict(parse_qsl(parts.query)); query['api_key']=os.environ['OPENALEX_API_KEY']
        return urlunsplit(parts._replace(query=urlencode(query)))
    return url

def http_json(url, *, payload=None, tries=3, wait=1):
    headers={'Accept':'application/json','User-Agent':'literature-review-pipeline/2'}
    if payload is not None: headers['Content-Type']='application/json'
    if urlsplit(url).hostname=='api.semanticscholar.org' and os.environ.get('S2_API_KEY'):
        headers['x-api-key']=os.environ['S2_API_KEY']
    for attempt in range(tries):
        req=urllib.request.Request(authorized_url(url), data=None if payload is None else json.dumps(payload).encode(), headers=headers, method='GET' if payload is None else 'POST')
        try:
            with urllib.request.urlopen(req,timeout=45) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==tries-1:
                raise RuntimeError(f'HTTP {exc.code} from {urlsplit(url).hostname}') from None
            delay=exc.headers.get('Retry-After','')
            if delay.isdigit() and int(delay)>60:
                raise RuntimeError('Rate limited: retry later per Retry-After') from None
            time.sleep(int(delay) if delay.isdigit() else wait*2**attempt)
        except (urllib.error.URLError,TimeoutError) as exc:
            if attempt==tries-1: raise RuntimeError(f'transport error: {type(exc).__name__}') from None
            time.sleep(wait*2**attempt)

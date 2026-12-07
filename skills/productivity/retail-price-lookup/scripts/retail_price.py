#!/usr/bin/env python3
"""Fetch product JSON-LD candidates, never infer a verified SKU/price match."""
import argparse, hashlib, json, urllib.request, urllib.error
from datetime import datetime, timezone
from html.parser import HTMLParser

class LD(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.buf=[];self.blocks=[]
    def handle_starttag(self,tag,attrs):
        if tag=='script' and dict(attrs).get('type','').lower()=='application/ld+json':self.active=True;self.buf=[]
    def handle_data(self,data):
        if self.active:self.buf.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self.active:self.blocks.append(''.join(self.buf));self.active=False

def objects(value):
    if isinstance(value,list):
        for item in value:yield from objects(item)
    elif isinstance(value,dict):
        yield value
        for item in value.values():yield from objects(item)

def extract(text):
    parser=LD();parser.feed(text);products=[];links=[];errors=[]
    for n,block in enumerate(parser.blocks):
        try:payload=json.loads(block)
        except ValueError:errors.append({'block':n,'error':'invalid JSON-LD'});continue
        for row in objects(payload):
            types=row.get('@type',[]);types=[types] if isinstance(types,str) else types
            if 'Product' in types:
                offers=row.get('offers',[]);offers=[offers] if isinstance(offers,dict) else offers
                if not isinstance(offers,list):errors.append({'block':n,'error':'invalid offers'});continue
                products.append({'name':row.get('name'),'sku':row.get('sku'),'mpn':row.get('mpn'),'url':row.get('url'),'offers':[{k:o.get(k) for k in ('@type','price','lowPrice','highPrice','priceCurrency','availability','url','priceValidUntil','itemCondition','seller')} for o in offers if isinstance(o,dict)],'match_status':'requires-exact-SKU-review','vat':'unknown','shipping':'unknown'})
            if 'ListItem' in types:
                item=row.get('item'); link=row.get('url') or (item.get('url') if isinstance(item,dict) else item)
                if isinstance(link,str):links.append(link)
    return {'products':products,'listing_links':sorted(set(links)),'parse_errors':errors,'status':'candidates' if products or links else 'incomplete'}

def probe(url):
    result={'source_url':url,'retrieved_at':datetime.now(timezone.utc).isoformat()}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'retail-price-lookup/2'}),timeout=25) as r:
            body=r.read();result.update(http_status=r.status,final_url=r.geturl(),content_type=r.headers.get('Content-Type',''))
        if result['http_status']!=200 or 'html' not in result['content_type'].lower():raise ValueError('not a successful HTML detail/listing response')
        result['sha256']=hashlib.sha256(body).hexdigest();result.update(extract(body.decode('utf-8','replace')))
    except (OSError,ValueError) as exc:result.update(status='incomplete',error=str(exc))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('urls',nargs='+');a=ap.parse_args();results=[probe(u) for u in a.urls]
    print(json.dumps(results,ensure_ascii=False,indent=2));raise SystemExit(2 if any(r['status']=='incomplete' or r.get('parse_errors') for r in results) else 0)

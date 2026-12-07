import argparse, json
from urllib.parse import urlencode
from net import http_json
if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('names',nargs='+'); args=ap.parse_args()
    for name in args.names:
        data=http_json('https://api.openalex.org/sources?'+urlencode({'search':name,'per_page':5}))
        print(json.dumps({'query':name,'candidates':[{'id':r['id'],'title':r.get('display_name'),'issn':r.get('issn'),'issn_l':r.get('issn_l')} for r in data.get('results',[])]},ensure_ascii=False))

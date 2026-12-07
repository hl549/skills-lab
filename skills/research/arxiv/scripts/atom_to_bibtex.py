#!/usr/bin/env python3
import argparse,re,xml.etree.ElementTree as ET

def convert(path):
    ns={'a':'http://www.w3.org/2005/Atom','arxiv':'http://arxiv.org/schemas/atom'}
    root=ET.parse(path).getroot();entry=root.find('a:entry',ns)
    if entry is None:raise ValueError('no Atom entry')
    def text(tag):
        v=entry.findtext(tag,default='',namespaces=ns).strip()
        if not v:raise ValueError('missing '+tag)
        return ' '.join(v.split())
    url=text('a:id')
    if '/abs/' not in url:raise ValueError('not a paper identity (possibly API error)')
    aid=url.split('/abs/',1)[1];title=text('a:title');year=text('a:published')[:4]
    authors=[a.findtext('a:name',namespaces=ns) for a in entry.findall('a:author',ns)]
    if not authors or any(not a for a in authors):raise ValueError('missing author')
    # Do not invent a category when metadata is absent.
    cat=entry.find('arxiv:primary_category',ns)
    fields={'title':title,'author':' and '.join(authors),'year':year,'eprint':aid,'archivePrefix':'arXiv','url':url}
    if cat is not None:fields['primaryClass']=cat.get('term','')
    # Preserve supplied TeX; escape bare BibTeX-sensitive percent/ampersand/hash/underscore.
    escape=lambda s:re.sub(r'(?<!\\)([%&#_])',r'\\\1',s)
    key='arxiv'+re.sub(r'[^A-Za-z0-9]','',aid)
    return '@misc{'+key+',\n'+',\n'.join('  '+k+' = {'+escape(v)+'}' for k,v in fields.items())+'\n}\n'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('atom');a=p.parse_args()
    print(convert(a.atom),end='')

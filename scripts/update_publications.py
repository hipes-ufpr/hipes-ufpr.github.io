#!/usr/bin/env python3
"""Fetch only the four individual DBLP XML exports; fail closed on errors."""
import json, re, time, html, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
TYPES = {'article','inproceedings','proceedings','book','incollection','phdthesis','mastersthesis','www','data'}

def parse_xml(raw):
    # DBLP uses named character entities; normalize HTML-compatible entities
    # without changing XML's five built-in entities or numeric references.
    source = raw.decode('utf-8-sig')
    source = re.sub(r'<!DOCTYPE[^>]*(?:\[[\s\S]*?\]\s*)?>', '', source, count=1)
    def entity(m):
        name = m.group(1)
        if name in {'amp','lt','gt','quot','apos'}: return m.group(0)
        value = html.unescape(m.group(0))
        if value == m.group(0): raise ValueError(f'Unknown XML entity: {name}')
        return ''.join(f'&#{ord(c)};' for c in value)
    return ET.fromstring(re.sub(r'&([A-Za-z][A-Za-z0-9]+);', entity, source))

def text(node, tag):
    el = node.find(tag)
    return ''.join(el.itertext()).strip() if el is not None else ''

def extract(raw, pid, name):
    root = parse_xml(raw)
    if root.tag != 'dblpperson': raise ValueError(f'Unexpected DBLP root for {name}: {root.tag}')
    result = []
    for record in root.findall('./r/*'):
        key = record.get('key','')
        year = text(record,'year')
        title = text(record,'title')
        if record.tag not in TYPES or key.startswith('homepages/') or not key or not title or not year.isdigit(): continue
        authors = [''.join(a.itertext()).strip() for a in record.findall('author')]
        if not authors: authors = [''.join(a.itertext()).strip() for a in record.findall('editor')]
        links = [''.join(e.itertext()).strip() for e in record.findall('ee')]
        doi = next((u for u in links if u.startswith(('https://doi.org/','http://doi.org/','https://dx.doi.org/'))), '')
        kind = 'preprint' if key.startswith('journals/corr/') else record.tag
        result.append(dict(key=key, title=title, year=int(year), authors=authors, venue=text(record,'journal') or text(record,'booktitle') or text(record,'publisher') or text(record,'school') or text(record,'series'), kind=kind, doi=doi, url='https://dblp.org/rec/'+quote(key,safe='/'), faculty=[pid]))
    if not result: raise ValueError(f'No publication records for {name}')
    return result

def download(pid):
    url = f'https://dblp.org/pid/{pid}.xml'
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent':'HiPES-UFPR academic bibliography (hipes@inf.ufpr.br)'}), timeout=45) as response:
                return response.read()
        except OSError:
            if attempt == 2: raise
            time.sleep(3 * (attempt+1))

def main():
    people=json.loads((ROOT/'data/people.json').read_text())
    merged={}
    for person in people:
        pid=person['dblp_pid']; name=person['name']
        records=extract(download(pid),pid,name)
        print(f'{name}: {len(records)} records', flush=True)
        for record in records:
            if record['key'] in merged:
                existing=merged[record['key']]
                existing['faculty']=sorted(set(existing['faculty']+record['faculty']))
            else: merged[record['key']]=record
        time.sleep(1)
    payload={'updated':datetime.now(timezone.utc).strftime('%Y-%m-%d'), 'years':sorted({x['year'] for x in merged.values()},reverse=True), 'kinds':sorted({x['kind'] for x in merged.values()}), 'items':sorted(merged.values(), key=lambda x:(-x['year'],x['title'].casefold(),x['key']))}
    out=ROOT/'data/publications.json'; temp=out.with_suffix('.tmp'); temp.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); temp.replace(out)
    print(f'{len(merged)} unique publications')
if __name__=='__main__': main()

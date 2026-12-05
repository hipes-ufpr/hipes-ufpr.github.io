#!/usr/bin/env python3
"""Consolidate faculty bibliography from the official DBLP SPARQL endpoint."""
import json, re, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
ROOT = Path(__file__).resolve().parent.parent
ENDPOINT = 'https://sparql.dblp.org/sparql'
PREFIX = 'PREFIX dblp: <https://dblp.org/rdf/schema#>\n'

def query(pid):
    if not re.fullmatch(r'[0-9]+/[A-Za-z0-9-]+', pid): raise ValueError(f'Invalid PID: {pid}')
    return PREFIX + f'''SELECT DISTINCT ?publication ?title ?year ?venue ?doi ?kind ?ordinal ?author
WHERE {{
  ?publication dblp:authoredBy <https://dblp.org/pid/{pid}> ;
    dblp:title ?title ; dblp:yearOfPublication ?year .
  OPTIONAL {{ ?publication dblp:publishedIn ?venue . }}
  OPTIONAL {{ ?publication dblp:doi ?doi . }}
  OPTIONAL {{ ?publication dblp:bibtexType ?kind . }}
  OPTIONAL {{ ?publication dblp:hasSignature ?signature .
    ?signature a dblp:AuthorSignature ; dblp:signatureOrdinal ?ordinal ; dblp:signatureDblpName ?author . }}
}}
'''

def extract(payload, pid):
    records = {}
    for row in payload['results']['bindings']:
        def val(k): return row.get(k, {}).get('value', '')
        url, title, year = val('publication'), val('title'), val('year')
        if not url.startswith('https://dblp.org/rec/') or not title or not year.isdigit(): continue
        key = url.removeprefix('https://dblp.org/rec/')
        if key.startswith('homepages/'): continue
        kind = val('kind').rsplit('#',1)[-1].rsplit('/',1)[-1].lower()
        if not kind: kind = 'article' if key.startswith('journals/') else 'inproceedings' if key.startswith('conf/') else 'other'
        if key.startswith('journals/corr/'): kind = 'preprint'
        item = records.setdefault(key, dict(key=key, title=title, year=int(year), venue='', doi='', kind=kind, url=url, faculty=[pid], authors={}))
        if val('venue'): item['venue'] = min(filter(None,[item['venue'],val('venue')]))
        doi = val('doi')
        if doi.startswith('10.'): doi = 'https://doi.org/' + doi
        if doi.startswith(('https://doi.org/','http://doi.org/')): item['doi'] = min(filter(None,[item['doi'],doi]))
        if val('author') and val('ordinal').isdigit(): item['authors'][int(val('ordinal'))] = val('author')
    if not records: raise ValueError(f'No publications returned for {pid}')
    for item in records.values(): item['authors'] = [name for _,name in sorted(item['authors'].items())]
    return list(records.values())

def download(pid, name):
    url = ENDPOINT + '?' + urlencode({'query':query(pid)})
    for attempt in range(3):
        try:
            req = Request(url, headers={'Accept':'application/sparql-results+json','User-Agent':'HiPES-UFPR bibliography (hipes@inf.ufpr.br)'})
            with urlopen(req, timeout=90) as response:
                if response.status != 200: raise ValueError(f'HTTP {response.status}')
                payload = json.load(response)
            return extract(payload,pid)
        except (OSError, ValueError, KeyError) as exc:
            print(f'{name}: attempt {attempt+1}: {exc}',flush=True)
            if attempt == 2: raise
            time.sleep(5*(attempt+1))

def main():
    people=json.loads((ROOT/'data/people.json').read_text())
    merged={}
    for person in people:
        pid,name=person['dblp_pid'],person['name']
        records=download(pid,name)
        print(f'{name}: {len(records)} records',flush=True)
        for record in records:
            old=merged.get(record['key'])
            if old is None: merged[record['key']]=record
            else:
                old['faculty']=sorted(set(old['faculty']+record['faculty']))
                for field in ('authors','venue','doi'):
                    if not old[field]: old[field]=record[field]
        time.sleep(1)
    items=sorted(merged.values(),key=lambda x:(-x['year'],x['title'].casefold(),x['key']))
    payload=dict(updated=datetime.now(timezone.utc).strftime('%Y-%m-%d'),years=sorted({x['year'] for x in items},reverse=True),kinds=sorted({x['kind'] for x in items}),items=items)
    out=ROOT/'data/publications.json'; temp=out.with_suffix('.tmp'); temp.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); temp.replace(out)
    print(f'{len(items)} unique publications')
if __name__=='__main__': main()

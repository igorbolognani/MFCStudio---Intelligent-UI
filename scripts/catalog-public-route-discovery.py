#!/usr/bin/env python3
"""Discover public bibliographic routes for catalogue DOIs; restartable cache.

Usage: python scripts/catalog-public-route-discovery.py DATABASE.sqlite OUTPUT_DIR
Candidate links are NOT verified full texts. This tool performs no scientific
screening and never writes to the input database. It observes publishers' access
controls, and records only links returned as free or open by Europe PMC.
"""
import argparse
import csv
import hashlib
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def discover(database, out, batch_size=30, limit=1200):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    cache = out/'cache'; cache.mkdir(exist_ok=True)
    with sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro', uri=True) as db:
        aims = db.execute('''SELECT article_key,doi FROM fila_prioritaria
            WHERE acao IN ('recover','confirm') AND doi IS NOT NULL
            ORDER BY CASE rota_indexada WHEN 'yes' THEN 0 ELSE 1 END,posicao''').fetchall()
    ids = {doi.lower():key for key,doi in aims if doi.startswith('10.') and len(doi.split())==1}
    ids = dict(list(ids.items())[:limit]); dois = list(ids)
    routes = set(); failures = []; matched=set()
    for i in range(0,len(dois),batch_size):
        batch=dois[i:i+batch_size]
        query=' OR '.join(f'DOI:"{d}"' for d in batch)
        url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=query,format='json',resultType='core',pageSize=100))
        file=cache/(hashlib.sha256(url.encode()).hexdigest()+'.json')
        try:
            if file.exists():
                raw=file.read_bytes()
            else:
                request=urllib.request.Request(url,headers={'User-Agent':'MFCStudio bibliography audit/1.0'})
                with urllib.request.urlopen(request,timeout=18) as fd:raw=fd.read()
                json.loads(raw); tmp=file.with_suffix('.tmp');tmp.write_bytes(raw);tmp.replace(file)
                time.sleep(0.6)
            result=json.loads(raw)['resultList']['result']
        except (OSError,ValueError,KeyError) as err:
            failures.append({'doi_count':len(batch),'cache_key':file.stem,'error':str(err)[:200]})
            if isinstance(err,urllib.error.HTTPError) and err.code in (429,503):break
            continue
        for row in result:
            doi=row.get('doi','').lower()
            if doi not in ids:continue
            matched.add(doi)
            for u in row.get('fullTextUrlList',{}).get('fullTextUrl',[]):
                link=u.get('url',''); a=u.get('availabilityCode','')
                if a in ('F','OA') and link.startswith(('https://','http://')):
                    routes.add((ids[doi],doi,link,'Europe PMC',a,'candidate'))
    with (out/'routes.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['article_key','doi','url','source','availability','state']);w.writerows(sorted(routes))
    stats={'requested':len(dois),'matched':len(matched),'routes':len(routes),'failures':failures}
    (out/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('database');p.add_argument('output');p.add_argument('--batch-size',type=int,default=30);p.add_argument('--limit',type=int,default=1200);a=p.parse_args()
    if not 1<=a.batch_size<=50 or a.limit<1:p.error('Invalid batch size or limit')
    print(json.dumps(discover(a.database,a.output,a.batch_size,a.limit),indent=2))

#!/usr/bin/env python3
"""DOI-first catalog route discovery: OpenAlex batches and independent OpenAIRE fallback.
Candidates are not recovered full texts. Open repositories and openly accessible copies
are queried, with attempted DOI lists, caching and API errors retained. The input
SQLite catalog is read-only. Re-run using the same output directory to reuse metadata.
OpenAIRE unknown-access links are repository landing pages for manual inspection only.

Usage: python scripts/catalog-doi-multiroute.py catalog.sqlite out --limit 2200 --openaire-limit 140
"""
import argparse
import sqlite3,json,urllib.parse,urllib.request,hashlib,time,concurrent.futures,collections,re
from pathlib import Path
B=None
cache=None
rows={}
def req(u):
 p=cache/(hashlib.sha256(u.encode()).hexdigest()+'.json')
 if p.exists():return json.loads(p.read_bytes())
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'MFC Studio bibliographic catalogue/1.0'}),timeout=15) as f:
   b=f.read(8*1024*1024)
  x=json.loads(b);p.write_bytes(b);return x
 except Exception as e:return {'error':str(e)}
def listify(x):return x if isinstance(x,list) else [x] if isinstance(x,dict) else []
def route(r,doi,url,provider,access,version=''):
 if not isinstance(url,str) or not url.startswith(('https://','http://')) or '/pubmed/' in url or 'pubmed.ncbi.nlm.nih.gov' in url or 'doi.org/' in url or url.startswith('https://openalex.org/'):return
 r.append(dict(key=rows[doi]['key'],doi=doi,url=url,provider=provider,access=access,version=version))
def alex(batch):
 u='https://api.openalex.org/works?'+urllib.parse.urlencode(dict(filter='doi:'+'|'.join(batch),per_page=100,select='doi,locations,open_access,is_retracted'))
 x=req(u);r=[]
 for a in x.get('results',[]):
  doi=(a.get('doi') or '').split('doi.org/')[-1].lower()
  if doi not in rows or a.get('is_retracted'):continue
  for l in a.get('locations',[]):
   if l.get('is_oa'):
    for url in [l.get('pdf_url'),l.get('landing_page_url')]:route(r,doi,url,'OpenAlex','OA',l.get('version'))
 return dict(provider='OpenAlex',n=len(batch),matched=len(x.get('results',[])),routes=r,error=x.get('error'))
def openaire(doi):
 u='https://api.openaire.eu/search/publications?'+urllib.parse.urlencode(dict(doi=doi,format='json'))
 x=req(u);r=[];matches=0
 for a in listify(((x.get('response') or {}).get('results') or {}).get('result')):
  v=a.get('metadata',{}).get('oaf:entity',{}).get('oaf:result',{})
  ids=[str(p.get('$','')).lower() for p in listify(v.get('pid')) if p.get('@classid')=='doi']
  if doi not in ids:continue
  matches+=1
  for inst in listify(v.get('children',{}).get('instance')):
   access=inst.get('accessright',{}).get('@classid')
   # Open access or free copies only, plus unknown access repository landing page for inspection.
   host=inst.get('hostedby',{});hostid=host.get('@id','');name=host.get('@name','')
   if access not in ('OPEN','OPEN_ACCESS','FREE') and not (access=='UNKNOWN' and ('opendoar' in hostid or 'repository' in name.lower()) and name!='Unknown Repository'):continue
   for item in listify(inst.get('url')) + [u for w in listify(inst.get('webresource')) for u in listify(w.get('url'))]:
    route(r,doi,item.get('$'),'OpenAIRE '+name,access,inst.get('instancetype',{}).get('@classname',''))
 return dict(provider='OpenAIRE',n=1,matched=matches,routes=r,error=x.get('error'),doi=doi)

def main():
 global B,cache,rows
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('database',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--limit',type=int,default=2200);p.add_argument('--openaire-limit',type=int,default=140)
 a=p.parse_args()
 if a.limit<1 or a.openaire_limit<0:p.error('Invalid limits')
 B=a.output;cache=B/'meta';cache.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(a.database.resolve().as_uri()+'?mode=ro',uri=True) as db:
  db.row_factory=sqlite3.Row
  for r in db.execute("""select p.*,f.acao from publications p join fila_prioritaria f on f.article_key=p.key
    where f.acao in ('recover','confirm','screen') and p.doi like '10.%' and p.editorial is null
    order by case f.acao when 'screen' then 0 when 'confirm' then 1 else 2 end,
    case p.open_route_indexed when 'yes' then 0 else 1 end,f.posicao"""):
   doi=r['doi'].lower().strip()
   if re.fullmatch(r'10\.\d{4,9}/\S+',doi):rows[doi]=dict(r)
 targets=list(rows)[:a.limit]
 checked=set();summary=collections.Counter()
 with open(B/'openalex.jsonl','w',encoding='utf-8') as f, concurrent.futures.ThreadPoolExecutor(4) as pool:
  for i,x in enumerate(pool.map(alex,[targets[i:i+45] for i in range(0,len(targets),45)])):
   x['requested_dois']=targets[i*45:(i+1)*45]
   f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush()
   checked.update(r['doi'] for r in x['routes'])
   summary['openalex_requested']+=x['n'];summary['openalex_matched']+=x['matched'];summary['openalex_routes']+=len(x['routes'])
   if x['error']:summary['openalex_errors']+=1
 subset=[doi for doi in targets if doi not in checked][:a.openaire_limit]
 with open(B/'openaire.jsonl','w',encoding='utf-8') as f,concurrent.futures.ThreadPoolExecutor(4) as pool:
  for x in pool.map(openaire,subset):
   f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush()
   summary['openaire_requested']+=x['n'];summary['openaire_matched']+=x['matched'];summary['openaire_routes']+=len(x['routes'])
   if x['error']:summary['openaire_errors']+=1
 (B/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Independent batch discovery via OpenAIRE + OA metadata. Read-only catalog."""
import sqlite3,json,urllib.parse,urllib.request,urllib.error,hashlib,time,concurrent.futures,collections,re,sys,unicodedata
from pathlib import Path
import argparse
ROOT=Path(__file__).parent
B=None
cache=None
db=None
rows={}
doi_to_key={}
def configure(database, output):
 global B,cache,db,rows,doi_to_key
 B=Path(output); B.mkdir(parents=True,exist_ok=True)
 cache=B/'meta';cache.mkdir(exist_ok=True)
 db=sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
 rows={r['key']:dict(r) for r in db.execute("select p.*,f.acao from publications p join fila_prioritaria f on f.article_key=p.key where f.acao in ('recover','confirm','screen','methods','admission','gaps') and p.editorial is null")}
 doi_to_key={}
 for k,r in rows.items():
  for d in (r['doi'] or '').lower().split():
   if re.fullmatch(r'10\.\d{4,9}/\S+',d): doi_to_key[d]=k

def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',re.sub(r'<[^>]+>','',s or '')).lower())
def req(url):
 f=cache/(hashlib.sha256(url.encode()).hexdigest()+'.json')
 if f.exists():return json.loads(f.read_bytes()),None
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MFC Studio bibliographic catalogue/1.0'}),timeout=23) as a:
   b=a.read(16*1024*1024+1)
  if len(b)>16*1024*1024:raise ValueError('oversize')
  o=json.loads(b);f.write_bytes(b);return o,None
 except Exception as e:return {},str(e)[:180]
def L(x):return x if isinstance(x,list) else [x] if isinstance(x,dict) else []
def url_ok(u):return isinstance(u,str) and u.startswith(('https://','http://')) and not ('doi.org/' in u or 'pubmed.ncbi.nlm.nih.gov' in u or 'openalex.org/' in u or 'api.crossref.org/' in u)
def route(doi,u,provider,access,version='',meta=''):
 if not url_ok(u):return None
 return dict(key=doi_to_key[doi],doi=doi,url=u,provider=provider,access=access,version=version,metadata_digest=meta)
def get_openaire(batch):
 u='https://api.openaire.eu/search/publications?'+urllib.parse.urlencode(dict(doi=','.join(batch),format='json',size=50))
 o,err=req(u);rs=[];matched=set();metadata=[]
 for a in L(((o.get('response') or {}).get('results') or {}).get('result')):
  v=a.get('metadata',{}).get('oaf:entity',{}).get('oaf:result',{})
  ids=[str(p.get('$','')).lower() for p in L(v.get('pid')) if p.get('@classid')=='doi']
  for doi in set(ids)&set(batch):
   matched.add(doi);digest=hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
   title=' '.join(str(t.get('$') or '') for t in L(v.get('title')))
   for inst in L((v.get('children') or {}).get('instance')):
    access=(inst.get('accessright')or{}).get('@classid');host=inst.get('hostedby') or {};name=host.get('@name') or '';hid=host.get('@id') or ''
    if access not in ('OPEN','OPEN_ACCESS','FREE') and not (access=='UNKNOWN' and ('opendoar' in hid or 'repository' in name.lower()) and name!='Unknown Repository'):continue
    for t in L(inst.get('url'))+[x for w in L(inst.get('webresource')) for x in L(w.get('url'))]:
     r=route(doi,t.get('$'),'OpenAIRE '+name,access,(inst.get('instancetype') or {}).get('@classname',''),digest)
     if r:rs.append(r)
   metadata.append(dict(key=doi_to_key[doi],doi=doi,title=title,source=u,digest=digest))
 # Preserve exact requests and matches; don't treat no records as absence.
 return dict(provider='OpenAIRE',requested=batch,matched=sorted(matched),routes=list({(r['key'],r['url'],r['provider']):r for r in rs}.values()),metadata=metadata,error=err)
def get_alex(batch):
 u='https://api.openalex.org/works?'+urllib.parse.urlencode(dict(filter='doi:'+'|'.join(batch),per_page=100,select='doi,title,type,publication_year,abstract_inverted_index,locations,open_access,is_retracted,authorships'))
 o,err=req(u);rs=[];metadata=[];matched=set()
 for x in o.get('results',[]):
  doi=(x.get('doi')or'').split('doi.org/')[-1].lower()
  if doi not in batch:continue
  matched.add(doi);p=rows[doi_to_key[doi]]
  idx=x.get('abstract_inverted_index')or{};w={i:t for t,l in idx.items() for i in l};abstract=' '.join(w[i]for i in sorted(w));digest=hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
  metadata.append(dict(key=p['key'],doi=doi,title=x.get('title'),type=x.get('type'),year=x.get('publication_year'),abstract=abstract,first_author=(x.get('authorships')or[{}])[0].get('author',{}).get('display_name'),retracted=x.get('is_retracted'),digest=digest,source='https://api.openalex.org/works/https://doi.org/'+doi))
  if x.get('is_retracted'):continue
  for l in x.get('locations',[]):
   if l.get('is_oa'):
    for u2 in [l.get('pdf_url'),l.get('landing_page_url')]:
     r=route(doi,u2,'OpenAlex','OA',l.get('version'),digest)
     if r:rs.append(r)
 return dict(provider='OpenAlex',requested=batch,matched=sorted(matched),routes=list({(r['key'],r['url']):r for r in rs}.values()),metadata=metadata,error=err)
def rank(d):
 p=rows[doi_to_key[d]]
 # Historical queue priority, then evidence of possible open route and MFC relevance,
 # then years. Do not query oldest irrelevant hits first.
 return ({'screen':0,'confirm':1,'methods':2,'admission':3,'gaps':4,'recover':5}[p['acao']],p['open_route_indexed']!='yes',not re.search('microbial fuel cell|bioelectrochemical|bioelectricity',p['title'],re.I),not d.startswith('10.1016'),-int(p['year']) if (p['year']or'').isdigit() else 0,d)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('database',help='Existing MFC SQLite catalog (read-only)')
 parser.add_argument('output',help='Local output directory; keep the metadata cache private')
 parser.add_argument('--provider',choices=['openaire','alex'],required=True)
 parser.add_argument('--limit',type=int,default=3000)
 parser.add_argument('--dry-run',action='store_true')
 parser.add_argument('--retry-matched',action='store_true',help='Repeat previously successful queries instead of advancing the queue')
 args=parser.parse_args()
 configure(args.database,args.output)
 mode=args.provider;label={'openaire':'OpenAIRE','alex':'OpenAlex'}[mode]
 per_batch=10 if mode=='openaire' else 45
 seen=set()
 if not args.retry_matched:
  for (table,) in db.execute("select name from sqlite_master where type='table' and name like 'consulta_doi_%'"):
   if not re.fullmatch('consulta_doi_[0-9]+',table):continue
   seen.update(x[0] for x in db.execute(f'SELECT doi FROM {table} WHERE provider=? AND error IS NULL AND matched=1',(label,)))
  log=B/(mode+'.jsonl')
  if log.exists():
   for line in log.read_text().splitlines():
    try:
     x=json.loads(line)
     if not x.get('error'):seen.update(x.get('matched',[]))
    except ValueError:pass
 ds=sorted((d for d in doi_to_key if d not in seen),key=rank)[:max(0,args.limit)]
 print(mode,len(ds),'target',len(seen),'already matched',flush=True)
 if args.dry_run:return
 fn=get_openaire if mode=='openaire' else get_alex
 # Journaled output and cache allow automatic resume. API routes remain candidates.
 with open(B/(mode+'.jsonl'),'a',encoding='utf-8')as f,concurrent.futures.ThreadPoolExecutor(5 if mode=='openaire' else 3)as pool:
  for i,x in enumerate(pool.map(fn,[ds[i:i+per_batch]for i in range(0,len(ds),per_batch)]),1):
   f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush()
   if i%10==0 or x['error']:print(mode,i,'matched',len(x['matched']),'routes',len(x['routes']),'error',x['error'],flush=True)
if __name__=='__main__':main()

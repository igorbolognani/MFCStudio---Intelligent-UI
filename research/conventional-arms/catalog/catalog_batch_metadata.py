#!/usr/bin/env python3
"""Fetch evidence candidates for MFC catalog review. No automatic screening/admission.
Usage: python catalog_batch_metadata.py queue.json metadata.jsonl --workers 8
Input: JSON array of records with key, doi, title, optional pmcid/pmid.
Output: append-only JSONL receipts; reruns skip completed keys, preserve failures.
"""
import argparse, concurrent.futures, hashlib, html, json, pathlib, re, urllib.parse, urllib.request, unicodedata

def clean(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x or ''))).strip()
def norm(x): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', clean(x)).lower())
def tokens(x): return set(re.findall(r'[a-z0-9]{3,}', unicodedata.normalize('NFKD', clean(x)).lower()))
def fetch_json(url):
    req=urllib.request.Request(url,headers={'User-Agent':'MFC Studio Catalog (scientific bibliographic review)','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=18) as res: raw=res.read()
    return json.loads(raw),hashlib.sha256(raw).hexdigest()
def get_record(row):
    doi=(row.get('doi') or '').strip().lower(); result={'key':row['key'],'catalog_title':row.get('title'),'requested_doi':doi,'attempts':[],'candidate':None}
    if not re.fullmatch(r'10\.\d{4,9}/\S+',doi):return result
    url='https://api.crossref.org/works/'+urllib.parse.quote(doi,safe='/')
    try:
        data,sha=fetch_json(url);m=data['message'];title=' '.join(m.get('title',[]));identity=(m.get('DOI','').lower()==doi)
        result['attempts'].append({'provider':'Crossref','url':url,'sha256':sha,'doi_exact':identity})
        if identity:result['candidate']={'doi':m['DOI'],'title':title,'abstract':clean(m.get('abstract')),'type':m.get('type'),'source':url,'links':m.get('link',[]),'licenses':m.get('license',[])}
    except Exception as exc:result['attempts'].append({'provider':'Crossref','url':url,'error':str(exc)})
    if not result['candidate'] or not result['candidate']['abstract']:
        terms='DOI:'+doi
        if row.get('pmid'):terms='EXT_ID:'+str(row['pmid'])+' AND SRC:MED'
        url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode({'query':terms,'format':'json','resultType':'core','pageSize':'5'})
        try:
            data,sha=fetch_json(url); matches=[x for x in data.get('resultList',{}).get('result',[]) if x.get('doi','').lower()==doi];result['attempts'].append({'provider':'Europe PMC','url':url,'sha256':sha,'doi_exact':len(matches)==1})
            if len(matches)==1:
                m=matches[0];result['candidate']={'doi':m['doi'],'title':m.get('title'),'abstract':clean(m.get('abstractText')),'type':m.get('pubTypeList'),'source':url,'pmcid':m.get('pmcid'),'pmid':m.get('id')}
        except Exception as exc:result['attempts'].append({'provider':'Europe PMC','url':url,'error':str(exc)})
    c=result['candidate']
    if c:
        a=tokens(row.get('title'));b=tokens(c.get('title'));result['title_exact_normalized']=norm(row.get('title'))==norm(c.get('title'));result['title_token_similarity']=len(a&b)/max(1,len(a|b));result['requires_human_identity_review']=not result['title_exact_normalized'];result['abstract_present']=bool(c['abstract'])
    # These are evidence candidates only. A body, completed method, or resolved screen never follows from metadata alone.
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('queue',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
    q=json.loads(args.queue.read_text());seen=set();pending=[]
    if args.output.exists():
        for line in args.output.read_text().splitlines():
            try:seen.add(json.loads(line)['key'])
            except (ValueError,KeyError):continue
    for row in q:
        k=row['key']
        if k not in seen:pending.append(row);seen.add(k)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('a',encoding='utf-8') as f, concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(12,args.workers))) as ex:
        for result in ex.map(get_record,pending):f.write(json.dumps(result,ensure_ascii=False)+'\n');f.flush()
    print(f'{len(pending)} unique evidence candidates attempted; no catalog status changes.')
if __name__=='__main__':main()

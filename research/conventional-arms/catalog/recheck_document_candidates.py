import sqlite3,json,glob,fitz,re,unicodedata,html,os,collections
from pathlib import Path
from lxml import html as lh
from difflib import SequenceMatcher
import argparse
parser=argparse.ArgumentParser(description='Reexaminar documentos locais anteriormente rejeitados; resultados são candidatos, nunca admissões automáticas.')
parser.add_argument('database',type=Path,help='Catálogo SQLite')
parser.add_argument('logs_root',type=Path,help='Diretório com logs JSONL de recuperação')
parser.add_argument('output',type=Path,help='Saída local privada; não publicar texto integral')
args=parser.parse_args()
args.output.parent.mkdir(parents=True,exist_ok=True)
db=sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
p={r['key']:dict(r) for r in db.execute('select * from publications where confirmed=0 and editorial is null')}
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',html.unescape(s or '')).lower())
def toks(s):return set(re.findall(r'[a-z0-9]{3,}',unicodedata.normalize('NFKD',s.lower())))
seen=set();c=[];cnt=collections.Counter()
for f in args.logs_root.rglob('retrieval*.jsonl'):
 for line in f.read_text().splitlines():
  try:a=json.loads(line)
  except:continue
  k=a.get('key');path=a.get('path');sha=a.get('sha')
  if k not in p or not path or not Path(path).exists() or (k,sha) in seen:continue
  seen.add((k,sha));cnt[a.get('fmt')]+=1
  t=p[k]['title'];d=p[k]['doi'] or k
  u=norm(t);tok=toks(t)
  try:
   if a.get('fmt')=='pdf':
    doc=fitz.open(path)
    if len(doc)<2:continue
    fr='\n'.join(doc[i].get_text(sort=False) for i in range(min(3,len(doc))))
    clean=re.sub(r'\s+','',fr).lower();exact=any(x.lower() in clean for x in d.split())
    score=len(tok&toks(fr))/max(1,len(tok));title=u in norm(fr)
    if (exact and score>=.6) or title or score>=.95:
     c.append(dict(key=k,title=t,doi=d,a=a,exact=exact,score=round(score,2),title_exact=title,pages=len(doc),front=fr[:6500]))
    doc.close()
   elif a.get('fmt') in ('html','xml','jats'):
    raw=Path(path).read_bytes();tree=lh.fromstring(raw);[el.drop_tree() for el in tree.xpath('//script|//style|//nav|//footer|//header')]
    title=tree.xpath('//meta[@name="citation_title"]/@content|//meta[@property="og:title"]/@content|//h1/text()|//title/text()')
    doi=tree.xpath('//meta[@name="citation_doi"]/@content|//meta[@name="dc.identifier"]/@content|//meta[@name="DC.Identifier"]/@content')
    txt=' '.join(tree.itertext());front=txt[:7000]
    score=max([len(tok&toks(s))/max(1,len(tok)) for s in title]+[0]);te=any(u in norm(s) for s in title)
    exact=any(x.lower() in ' '.join(doi).lower() for x in d.split())
    heads=[' '.join(x.itertext()).strip() for x in tree.xpath('//h2|//h3|//h4')][:80]
    if (te or score>=.8) and len(txt)>9000 and (re.search(r'materials.{0,12}methods|experimental.{0,20}(?:method|setup|procedure)',txt,re.I) or re.search(r'(?:results|discussion|conclusion)', ' '.join(heads),re.I)):
     c.append(dict(key=k,title=t,doi=d,a=a,exact=exact,score=round(score,2),title_exact=te,bytes=len(raw),heads=heads,front=front,sample=txt[7000:12000]))
  except Exception:continue
json.dump(c,open(args.output,'w'),ensure_ascii=False)
print('scan',cnt,'candidates',len(c),'exact',sum(a['exact'] for a in c))
for i,x in enumerate(c):print(i,x['a']['fmt'],x['exact'],x['score'],x['key'],x['title'][:140])

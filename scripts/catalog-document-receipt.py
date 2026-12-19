#!/usr/bin/env python3
"""Create a conservative bibliographic receipt for a locally supplied article copy.

Usage: python scripts/catalog-document-receipt.py DATABASE.sqlite ARTICLE_KEY FILE SOURCE_URL
Requires pdftotext for PDFs. The receipt is deliberately a candidate: title/DOI
matching does not establish full-text completeness, scope, or eligibility.
"""
import argparse
import hashlib
import html
import json
import re
import sqlite3
import subprocess
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET


def norm(value):
    value = html.unescape(re.sub(r'<[^>]+>', '', value or ''))
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', value).lower())


def receipt(database, key, file, source):
    with sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro', uri=True) as db:
        row=db.execute('SELECT title,doi FROM publications WHERE key=?',(key,)).fetchone()
    if row is None:raise ValueError('Unknown catalogue key')
    title,doi=row; data=Path(file).read_bytes(); format='other';front='';body=''
    if data.startswith(b'%PDF'):
        format='pdf';body=subprocess.run(['pdftotext',str(file),'-'],capture_output=True,check=True,timeout=30).stdout.decode(errors='replace');front=body[:16000]
    else:
        try:
            root=ET.fromstring(data)
            if root.tag.endswith('article'):
                format='jats_xml';meta=next((x for x in root if x.tag.split('}')[-1]=='front'),None)
                front=' '.join(''.join(x.itertext()) for x in meta.iter() if x.tag.split('}')[-1] in ('article-title','article-id')) if meta is not None else ''
                body=' '.join(''.join(x.itertext()) for x in root.iter() if x.tag.split('}')[-1]=='body')
        except ET.ParseError:pass
    if format=='other':
        raw=data.decode(errors='replace'); format='html';front=' '.join(re.findall(r'<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>',raw,re.I|re.S))+' '+raw[:16000]; body=re.sub(r'<[^>]+>',' ',raw)
    title_match=bool(len(norm(title))>=20 and norm(title) in norm(front))
    doi_match=bool(doi and doi.lower() in re.sub(r'\s+','',html.unescape(front)).lower())
    section_signals=bool(re.search(r'\b(methods?|experimental)\b',body,re.I) and re.search(r'\b(results?|discussion|conclusions?)\b',body,re.I))
    return {'article_key':key,'source_url':source,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'format':format,'title_match':title_match,'doi_match':doi_match,'body_characters':len(body),'section_signals':section_signals,'state':'identity_candidate' if title_match and doi_match else 'identity_pending','scientific_review_required':True}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('database');p.add_argument('key');p.add_argument('file');p.add_argument('source_url');a=p.parse_args();print(json.dumps(receipt(a.database,a.key,a.file,a.source_url),indent=2))

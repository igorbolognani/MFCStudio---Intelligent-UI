#!/usr/bin/env python3
"""Identify standard article fields, without interpreting scientific eligibility.

JATS sections preserve document structure; publisher HTML uses article/main headings;
PDF uses form-feed pages and conservative heading patterns. The profile points reviewers
to methods, results, figures, tables and supplementary data. Missing headings are
not proof that a field was unreported; PDF parsing is particularly imperfect.
No profile establishes identity, full-text completeness, or reviewed methods.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from lxml import etree, html

HEADING = re.compile(r'^(?:\d+(?:\.\d+)*\.?\s+)?(?:abstract|introduction|materials(?:\s+and\s+methods)?|methods(?:\s+and\s+materials)?|methodology|experimental(?:\s+(?:section|setup|details|methods))?|results(?:\s+and\s+discussion)?|discussion|conclusions?|references|bibliography|supporting information|supplementary (?:material|information|data))\s*[:.]?$', re.I)
def profile(path):
    payload = path.read_bytes()
    result = dict(sha256=hashlib.sha256(payload).hexdigest(), bytes=len(payload),
                  format='unknown', headings=[], figure_locators=[], table_locators=[],
                  review_required=True)
    if payload.startswith(b'%PDF'):
        result['format']='pdf'
        text = subprocess.run(['pdftotext','-layout',str(path),'-'], capture_output=True,
                              check=True, timeout=30).stdout.decode(errors='replace')
        for n,page in enumerate(text.split('\f'),1):
            for line in page.splitlines():
                line=' '.join(line.split())
                if HEADING.fullmatch(line):result['headings'].append({'page':n,'heading':line})
                m=re.match(r'^(Fig(?:ure)?\.?|Table)\s+(S?\d+[A-Z]?)\b',line,re.I)
                if m:
                    kind='table_locators' if m[1].lower().startswith('table') else 'figure_locators'
                    result[kind].append({'page':n,'label':m.group()})
        return result
    try:
        tree=etree.fromstring(payload,etree.XMLParser(no_network=True,resolve_entities=False))
        if tree.tag=='article':
            result['format']='jats_xml'
            for node in tree.xpath('./body//sec/title'):
                result['headings'].append({'section_id':node.getparent().get('id'),'heading':' '.join(node.itertext()).strip()})
            for tag,key in [('fig','figure_locators'),('table-wrap','table_locators')]:
                for node in tree.xpath('./body//'+tag):
                    result[key].append({'id':node.get('id'),'label':' '.join(node.xpath('./label//text()'))})
            return result
    except etree.XMLSyntaxError:pass
    tree=html.fromstring(payload)
    result['format']='html'
    for el in tree.xpath('//article//h2|//article//h3|//main//h2|//main//h3|//article//h4'):
        result['headings'].append({'id':el.get('id'),'heading':' '.join(el.text_content().split())})
    result['figure_locators']=[{'id':el.get('id')} for el in tree.xpath('//article//figure')]
    result['table_locators']=[{'id':el.get('id')} for el in tree.xpath('//article//table')]
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('file',type=Path)
    print(json.dumps(profile(parser.parse_args().file),ensure_ascii=False,indent=2))

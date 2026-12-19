#!/usr/bin/env python3
"""Flag HTML publisher previews for documentary re-review; never promote a receipt.

Run with HTML paths, or --manifest containing one HTML path per line.
Outputs JSONL with file fingerprint and reasons, without article text.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from lxml import html


def audit(path):
    payload = path.read_bytes()
    root = html.fromstring(payload)
    headings = [' '.join(h.text_content().split()).casefold()
                for h in root.xpath('//h2|//h3')]
    gate = any(h in {'access this article', 'access options', 'purchase access'}
               for h in headings)
    sections = root.xpath('//*[starts-with(@id,"Sec")]')
    section_chars = sum(len(s.text_content().strip()) for s in sections)
    article_heads = [' '.join(h.text_content().split()).casefold()
                     for h in root.xpath('//article//h2|//article//h3|//main//h2|//main//h3')]
    methods = any(re.search(r'\b(methods|materials|experimental)\b', h)
                  for h in article_heads)
    results = any(re.search(r'\b(results|discussion|conclusions?)\b', h)
                  for h in article_heads)
    if gate and section_chars < 1000:
        state = 'preview_risk'
        reason = 'Publisher access heading; no substantive article sections detected.'
    else:
        state = 'manual_verification_required'
        reason = 'No definitive preview signal; full body and identity still require verification.'
    return dict(path=str(path), sha256=hashlib.sha256(payload).hexdigest(),
                state=state, reason=reason, access_heading=gate,
                section_chars=section_chars, methods_heading=methods, results_heading=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='*', type=Path)
    parser.add_argument('--manifest', type=Path)
    args = parser.parse_args()
    paths = args.paths
    if args.manifest:
        paths += [Path(s.strip()) for s in args.manifest.read_text().splitlines() if s.strip()]
    for path in dict.fromkeys(paths):
        try:
            print(json.dumps(audit(path), ensure_ascii=False))
        except (OSError, ValueError) as exc:
            print(json.dumps(dict(path=str(path), state='error', reason=str(exc))))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Audit and split a Library SQLite catalogue into restartable, disjoint work batches.

Usage: python scripts/catalog-library-audit.py CATALOG.sqlite --out worklists --size 100
Read-only: exporting a queue never changes a scientific decision or coverage flag.
The output contains bibliographic references only, not copies of articles.
"""
import argparse
import csv
import json
import math
import sqlite3
from collections import Counter
from pathlib import Path


def run(db, out, size, target):
    if size < 1 or not 0 < target <= 100:
        raise ValueError('Invalid batch size or target')
    connection = sqlite3.connect(Path(db).resolve().as_uri() + '?mode=ro', uri=True)
    connection.row_factory = sqlite3.Row
    with connection:
        if connection.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('SQLite integrity check failed')
        if connection.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('Foreign key integrity check failed')
        coverage = dict(connection.execute('SELECT * FROM coverage').fetchone())
        total = coverage['publications']
        if total != 7599:
            raise ValueError(f'Unexpected catalogue denominator: {total}')
        invalid = connection.execute('''SELECT count(*) FROM publications WHERE
            confirmed > body OR screened > confirmed OR methods > screened
            OR admitted > methods''').fetchone()[0]
        rows = [dict(r) for r in connection.execute('''SELECT article_key,acao,posicao,
            titulo,doi,fonte,rota_indexada,sinais FROM fila_prioritaria
            ORDER BY CASE acao WHEN 'gaps' THEN 0 WHEN 'methods' THEN 1
            WHEN 'admission' THEN 2 WHEN 'screen' THEN 3 WHEN 'confirm' THEN 4
            WHEN 'recover' THEN 5 ELSE 6 END, posicao, article_key''')]
        ids = [r['article_key'] for r in rows]
        if len(set(ids)) != len(ids):
            raise ValueError('Duplicated article across work queues')
        summary = {'coverage': coverage, 'stage_inconsistency_count': invalid, 'queue': dict(Counter(r['acao'] for r in rows)),
                   'target_pct': target, 'target_count': math.ceil(total*target/100),
                   'triaged_pct': round(100*coverage['screened']/total, 2)}
        summary['remaining_to_target'] = max(0, summary['target_count']-coverage['screened'])
        # Do not silently overwrite prior batch manifests or evidence.
        out = Path(out)
        out.mkdir(parents=True, exist_ok=False)
        (out/'coverage.json').write_text(json.dumps(summary, indent=2)+'\n')
        for start in range(0,len(rows),size):
            with (out/f'batch-{start//size+1:04d}.csv').open('w',encoding='utf-8',newline='') as fh:
                w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows[start:start+size])
        return summary


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database'); parser.add_argument('--out',required=True)
    parser.add_argument('--size',type=int,default=100); parser.add_argument('--target',type=float,default=30)
    args=parser.parse_args()
    print(json.dumps(run(args.database,args.out,args.size,args.target),indent=2))

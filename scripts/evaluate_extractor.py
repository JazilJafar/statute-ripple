from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import csv
from app.queries import build_graph
root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((root/'data'/'benchmark'/'references_gold.csv').open(encoding='utf-8')))
sections = [__import__('json').loads(line) for source in [root/'data'/'sample_sections.jsonl', root/'data'/'real_act_sections.jsonl'] for line in source.read_text(encoding='utf-8').splitlines() if line.strip()]
_, edges, _ = build_graph(sections)
pred = {(e['from'], e['to']) for e in edges if e['type']=='REFERS_TO'}
gold = {(r['source'],r['target']) for r in rows if r['target'] and r.get('verified','true').lower()=='true'}
tp=len(pred & gold); fp=len(pred-gold); fn=len(gold-pred)
print({'sample_size':len(rows), 'manually_verified':sum(r.get('verified','true').lower()=='true' for r in rows), 'TP':tp, 'FP':fp, 'FN':fn, 'precision': tp/(tp+fp) if tp+fp else 0, 'recall': tp/(tp+fn) if tp+fn else 0})

import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.queries import build_graph
try:
    import relate
except ImportError:
    relate = None

ROOT = Path(__file__).resolve().parents[1]
rows = []
for source in [ROOT/'data'/'sample_sections.jsonl', ROOT/'data'/'real_act_sections.jsonl']:
    rows.extend(json.loads(line) for line in source.read_text(encoding='utf-8').splitlines() if line.strip())
(ROOT/'store').mkdir(exist_ok=True)
(ROOT/'store'/'statute.json').write_text(json.dumps({'format':'portable-json-fallback','sections':rows}, indent=2), encoding='utf-8')
(ROOT/'store').mkdir(exist_ok=True)
rl = ROOT/'store'/'statute.rl'
if relate is None or not hasattr(relate, 'connect'):
    print('Relate client unavailable; JSON store rebuilt. Existing .rl store was preserved.')
    raise SystemExit(0)
if rl.exists(): rl.unlink()
with relate.connect(str(rl)) as conn:
    for s in rows:
        conn.execute('CREATE (:Section {id:$id, dataset:$dataset, act_id:$act_id, act_title:$act_title, jurisdiction:$jurisdiction, source_url:$source_url, retrieved_at:$retrieved_at, num:$num, title:$title, text:$text, version:$version})', s | {'id': f"{s['dataset']}:{s['num']}"})
    for dataset in sorted(set(x['dataset'] for x in rows)):
        subset=[x for x in rows if x['dataset']==dataset]
        _, edges, terms = build_graph(subset)
        for e in edges:
            if e['type']=='REFERS_TO':
                conn.execute('MATCH (a:Section {id:$a}), (b:Section {id:$b}) CREATE (a)-[:REFERS_TO {sentence:$sentence, method:$method, status:$status}]->(b)', {'a':f'{dataset}:{e["from"]}','b':f'{dataset}:{e["to"]}', **e})
            elif e['type']=='USES':
                term_id=f'{dataset}:{e["to_term"]}'
                conn.execute('MERGE (t:Term {id:$term_id}) SET t.name=$name, t.dataset=$dataset', {'term_id':term_id,'name':e['to_term'],'dataset':dataset})
                conn.execute('MATCH (a:Section {id:$a}), (t:Term {id:$term_id}) CREATE (a)-[:USES {sentence:$sentence, method:$method, status:$status}]->(t)', {'a':f'{dataset}:{e["from"]}','term_id':term_id, **e})
        for _, term in terms.items():
            term_id=f'{dataset}:{term["name"].lower()}'
            conn.execute('MERGE (t:Term {id:$term_id}) SET t.name=$name, t.dataset=$dataset', {'term_id':term_id,'name':term['name'].lower(),'dataset':dataset})
            conn.execute('MATCH (a:Section {id:$a}), (t:Term {id:$term_id}) CREATE (a)-[:DEFINES {sentence:$sentence, method:"rule-based", status:"needs review"}]->(t)', {'a':f'{dataset}:{term["defined_in"]}','term_id':term_id,'sentence':term['definition_sentence']})
print(f'Built store/statute.json and store/statute.rl with {len(rows)} sections')

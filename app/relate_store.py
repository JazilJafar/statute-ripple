"""Small persistence boundary. The JSON implementation is the portable fallback.

Keep all graph access behind this module so a verified Relate API/store can be
plugged in without changing the UI or impact logic.
"""
import json
from pathlib import Path

class Store:
    def __init__(self, path): self.path = Path(path)
    def load(self): return json.loads(self.path.read_text(encoding='utf-8'))

def load_store(path): return Store(path).load()

def relate_available():
    try:
        import relate
        return relate
    except ImportError:
        return None

def load_relate_sections(path):
    path = Path(path)
    relate = relate_available()
    if relate is None or not hasattr(relate, 'connect'):
        fallback = path.with_suffix('.json')
        from .queries import build_graph
        payload = load_store(fallback)
        _, edges, terms = build_graph(payload['sections'])
        dataset_by_num = {str(s['num']): s.get('dataset') for s in payload['sections']}
        for e in edges: e['dataset'] = dataset_by_num.get(str(e.get('from')))
        for t in terms.values(): t['dataset'] = dataset_by_num.get(str(t.get('defined_in')))
        return {'sections': payload['sections'], 'graph': (None, edges, terms), 'backend': 'json', 'node_count': len(payload['sections']) + len(terms), 'relationship_count': len(edges) + len(terms), 'last_query': 'JSON recovery path', 'storage_warning': 'Relate client unavailable; using the readable JSON export.'}
    with relate.connect(str(path), read_only=True) as conn:
        rows = conn.execute('MATCH (s:Section) RETURN s.dataset AS dataset, s.act_id AS act_id, s.act_title AS act_title, s.jurisdiction AS jurisdiction, s.source_url AS source_url, s.retrieved_at AS retrieved_at, s.num AS num, s.title AS title, s.text AS text, s.version AS version ORDER BY s.dataset, s.num').fetchall()
        sections = [dict(r) for r in rows]
        edges=[]
        for row in conn.execute('MATCH (a:Section)-[r:REFERS_TO]->(b:Section) RETURN a.dataset AS dataset, a.num AS source, b.num AS target, r.sentence AS sentence, r.method AS method, r.status AS status').fetchall():
            x=dict(row); edges.append({'dataset':x['dataset'],'from':str(x['source']),'to':str(x['target']),'type':'REFERS_TO','sentence':x['sentence'],'method':x['method'],'status':x['status']})
        terms={}
        for row in conn.execute('MATCH (a:Section)-[r:DEFINES]->(t:Term) RETURN a.dataset AS dataset, a.num AS source, t.name AS name, r.sentence AS sentence').fetchall():
            x=dict(row); terms[x['name'].lower()]={'name':x['name'],'defined_in':str(x['source']),'definition_sentence':x['sentence'],'dataset':x['dataset']}
        for row in conn.execute('MATCH (a:Section)-[r:USES]->(t:Term) RETURN a.dataset AS dataset, a.num AS source, t.name AS name, r.sentence AS sentence, r.method AS method, r.status AS status').fetchall():
            x=dict(row); edges.append({'dataset':x['dataset'],'from':str(x['source']),'to_term':x['name'].lower(),'type':'USES','sentence':x['sentence'],'method':x['method'],'status':x['status']})
        node_count = conn.execute('MATCH (n) RETURN count(n) AS n').single()['n']
        relationship_count = conn.execute('MATCH ()-[r]->() RETURN count(r) AS n').single()['n']
        return {'sections': sections, 'graph': (None, edges, terms), 'backend': 'relate', 'relate_version': getattr(relate, '__version__', 'unknown'), 'node_count': node_count, 'relationship_count': relationship_count, 'last_query': 'MATCH (s:Section) plus REFERS_TO, DEFINES, USES queries'}


import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
try:
    import relate
except ImportError:
    relate = None

from app.relate_store import load_relate_sections
from app.queries import impact

@unittest.skipUnless(relate is not None and hasattr(relate, 'connect'), 'native Relate client unavailable')
class RelateIntegrationTests(unittest.TestCase):
    def test_persistent_store_nodes_relationships_and_types(self):
        with relate.connect(str(ROOT/'store'/'statute.rl'), read_only=True) as conn:
            self.assertEqual(conn.execute('MATCH (n) RETURN count(n) AS n').single()['n'], 49)
            self.assertEqual(conn.execute('MATCH ()-[r]->() RETURN count(r) AS n').single()['n'], 14)
            types = {row['type'] for row in conn.execute('MATCH ()-[r]->() RETURN DISTINCT type(r) AS type').fetchall()}
            self.assertTrue({'REFERS_TO','DEFINES','USES'}.issubset(types))

    def test_relate_read_survives_new_connection(self):
        first = load_relate_sections(ROOT/'store'/'statute.rl')
        second = load_relate_sections(ROOT/'store'/'statute.rl')
        self.assertEqual(first['backend'], 'relate')
        self.assertEqual(len(first['sections']), len(second['sections']))

    def test_impact_uses_relate_loaded_graph(self):
        payload = load_relate_sections(ROOT/'store'/'statute.rl')
        sections = [x for x in payload['sections'] if x['dataset']=='fictional-demo']
        graph = ({str(x['num']):x for x in sections}, [e for e in payload['graph'][1] if e.get('dataset')=='fictional-demo'], {k:v for k,v in payload['graph'][2].items() if v.get('dataset')=='fictional-demo'})
        results = impact(sections, '2', depth=2, graph=graph)
        self.assertTrue(any(x['section']=='3' and x['relationship']=='REFERS_TO' for x in results))

if __name__ == '__main__': unittest.main()

class FallbackContractTests(unittest.TestCase):
    def test_fallback_accepts_string_path_and_is_explicit(self):
        payload = load_relate_sections(str(ROOT/'store'/'statute.rl'))
        if payload['backend'] == 'json':
            self.assertIn('JSON', payload['storage_warning'])

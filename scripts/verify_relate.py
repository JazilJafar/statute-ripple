"""Print concrete Relate-backed queries for the judge/demo checklist."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
import relate

STORE=ROOT/'store'/'statute.rl'
if not STORE.exists():
    raise SystemExit('Missing store/statute.rl. Run: python scripts/build_store.py')

with relate.connect(str(STORE), read_only=True) as conn:
    print(f'Relate version: {relate.__version__}')
    print(f'Store: {STORE}')
    print('Nodes:', conn.execute('MATCH (n) RETURN count(n) AS n').single()['n'])
    print('Relationships:', conn.execute('MATCH ()-[r]->() RETURN count(r) AS n').single()['n'])

    print('\n1. Section lookup (Relate)')
    print(conn.execute('MATCH (s:Section {dataset:$dataset, num:$num}) RETURN s.num AS num, s.title AS title, s.text AS text, s.source_url AS source_url', {'dataset':'fictional-demo','num':'3'}).fetchall())

    print('\n2. Direct dependencies (incoming REFERS_TO)')
    print(conn.execute('MATCH (target:Section {dataset:$dataset, num:$num})<- [r:REFERS_TO]-(source:Section) RETURN source.num AS source, target.num AS target, r.sentence AS evidence', {'dataset':'fictional-demo','num':'2'}).fetchall())

    print('\n3. Multi-hop dependency paths')
    print(conn.execute('MATCH p=(target:Section {dataset:$dataset, num:$num})<-[:REFERS_TO*1..3]-(source:Section) RETURN [n IN nodes(p) | n.num] AS path', {'dataset':'fictional-demo','num':'2'}).fetchall())

    print('\n4. Definition users')
    print(conn.execute('MATCH (definition:Section {dataset:$dataset, num:$num})-[:DEFINES]->(term:Term)<-[r:USES]-(user:Section) RETURN term.name AS term, user.num AS user, r.sentence AS evidence', {'dataset':'fictional-demo','num':'1'}).fetchall())

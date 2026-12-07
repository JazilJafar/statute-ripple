from collections import defaultdict

def split_sentences(text):
    import re
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]

def build_graph(sections):
    by_num = {str(s['num']): s for s in sections}
    edges = []
    terms = {}
    import re
    for s in sections:
        for sent in split_sentences(s['text']):
            for n in re.findall(r'\bsections?\s+(\d+)\b', sent, flags=re.I):
                if n in by_num and n != str(s['num']):
                    edges.append({'from': str(s['num']), 'to': n, 'type': 'REFERS_TO', 'sentence': sent, 'method': 'rule-based', 'status': 'needs review'})
        for term in re.findall(r'"([^"]+)"\s+means\s+(.+?)(?:\.|$)', s['text'], flags=re.I):
            name = term[0].strip()
            terms[name.lower()] = {'name': name, 'defined_in': str(s['num']), 'definition_sentence': next((x for x in split_sentences(s['text']) if name in x), s['text'])}
    for s in sections:
        for name, term in terms.items():
            if term['defined_in'] != str(s['num']) and name in s['text'].lower():
                sentence = next((x for x in split_sentences(s['text']) if name in x.lower()), s['text'])
                edges.append({'from': str(s['num']), 'to_term': name, 'type': 'USES', 'sentence': sentence, 'method': 'rule-based', 'status': 'needs review'})
    return by_num, edges, terms

def impact(sections, changed, depth=2, types=None, graph=None):
    by_num, edges, terms = graph if graph is not None else build_graph(sections)
    changed = str(changed); types = set(types or ['REFERS_TO','USES','DEFINES','REPLACES'])
    results = []
    frontier = [(changed, [changed], 0)]
    seen = {(changed, 0)}
    while frontier:
        current, path, dist = frontier.pop(0)
        if dist >= depth: continue
        for e in edges:
            if e.get('type') not in types: continue
            nxt = None
            if e['type'] == 'REFERS_TO' and e['to'] == current: nxt = e['from']
            if e['type'] == 'USES' and e['to_term'] in terms and terms[e['to_term']]['defined_in'] == changed and current == changed: nxt = e['from']
            if nxt and nxt not in path:
                p = path + [nxt]; d = dist + 1
                category = 'Directly connected' if d == 1 else 'Indirectly connected'
                if e['type'] == 'USES': category = 'Shared-definition connection'
                results.append({'section': nxt, 'title': by_num[nxt]['title'], 'category': category, 'distance': d, 'path': p, 'evidence': e['sentence'], 'relationship': e['type'], 'method': e['method'], 'status': e['status']})
                key = (nxt, d)
                if key not in seen: seen.add(key); frontier.append((nxt, p, d))
    dedup = {}
    for r in results: dedup.setdefault((r['section'], r['relationship'], tuple(r['path'])), r)
    return list(dedup.values())


import json, html, sys, datetime, os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from .relate_store import load_store, load_relate_sections
from .queries import impact, build_graph
from .diff import unified_diff
from .reports import impact_report
from .ui import PAGE as POLISHED_PAGE

ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'store'/'statute.json'
SIMULATIONS=ROOT/'store'/'simulations.json'
SOURCE_CATALOG=ROOT/'data'/'source_catalog.jsonl'

def data():
    rl = ROOT/'store'/'statute.rl'
    return load_relate_sections(rl)

def source_catalog():
    if not SOURCE_CATALOG.exists(): return []
    return [json.loads(line) for line in SOURCE_CATALOG.read_text(encoding='utf-8').splitlines() if line.strip()]

PAGE='''<!doctype html><html><head><meta charset="utf-8"><title>Statute Ripple</title><style>
:root{--paper:#f5f0e7;--ink:#24221e;--muted:#746e63;--accent:#b84b2f;--line:#d6cec1}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px Georgia,serif}header{padding:28px 6vw 18px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:end}h1{font-size:34px;margin:0 0 5px;letter-spacing:-1px}h2{font-size:22px;margin-top:0}p{line-height:1.5}.tag{color:var(--accent);font:12px Arial;text-transform:uppercase;letter-spacing:1px}.wrap{max-width:1250px;margin:0 auto;padding:28px 6vw}.grid{display:grid;grid-template-columns:330px 1fr;gap:22px}.card{background:#fffdf8;border:1px solid var(--line);padding:20px;margin-bottom:18px}.section-list button,.action{width:100%;background:none;border:0;border-bottom:1px solid var(--line);padding:12px 0;text-align:left;cursor:pointer;color:var(--ink);font:inherit}.section-list button:hover,.action:hover{color:var(--accent)}label{display:block;font:12px Arial;text-transform:uppercase;letter-spacing:.8px;color:var(--muted);margin:14px 0 6px}textarea,input,select{width:100%;padding:10px;border:1px solid var(--line);background:#fffdf8;color:var(--ink);font:15px Georgia,serif}textarea{min-height:120px}.primary{background:var(--accent);color:white;padding:11px 15px;border:0;cursor:pointer;margin-top:12px}.muted{color:var(--muted);font-size:13px}.pill{display:inline-block;border:1px solid var(--line);padding:4px 7px;font:11px Arial;margin:2px}.result{border-top:1px solid var(--line);padding:14px 0}.result h3{margin:0 0 4px;font-size:17px}.path{font-family:monospace;font-size:12px;color:#5f5a52}.diff{white-space:pre-wrap;background:#f0ebe1;padding:12px;font:13px Consolas,monospace}.graph{background:#222;padding:12px;color:#f5f0e7;min-height:280px;overflow:auto}.node{display:inline-block;border:1px solid #d8aa83;border-radius:18px;padding:8px 12px;margin:8px;background:#3b3028}.edge{color:#d8aa83;font:12px Arial}.disclaimer{border-left:3px solid var(--accent);padding-left:12px;color:var(--muted)}@media(max-width:800px){.grid{grid-template-columns:1fr}header{display:block}}
</style></head><body><header><div><div class="tag">Research tool · evidence first</div><h1>Statute Ripple</h1><div>One change. A thousand connections.</div></div><div class="muted">Potential impact, not legal advice</div></header><main class="wrap"><div class="grid"><aside><div class="card"><div class="tag">Dataset</div><select id="dataset"></select><label>Search</label><input id="search" placeholder="section, title, term"><div id="sections" class="section-list"></div></div><div class="card"><strong>Overview</strong><p id="metrics" class="muted"></p><p class="disclaimer">This tool supports research and navigation. Human legal review is required.</p></div></aside><section><div class="card"><div class="tag">What If?</div><h2 id="heading">Select a section</h2><div id="original" class="muted"></div><label>Proposed wording</label><textarea id="proposed" placeholder="Edit the selected provision here..."></textarea><div><label>Traversal depth</label><select id="depth"><option>1</option><option selected>2</option><option>3</option><option>4</option></select></div><button class="primary" onclick="analyse()">Analyse potential impact</button></div><div id="analysis" class="card" style="display:none"><div class="tag">Evidence-backed analysis</div><h2>Potentially affected provisions</h2><div id="diff"></div><div id="graph" class="graph"></div><div id="results"></div><button class="primary" onclick="downloadReport()">Download impact report</button></div></section></div></main><script>
let state={sections:[],selected:null,last:null};
async function boot(){let d=await fetch('/api/data').then(r=>r.json());state.sections=d.sections; document.getElementById('metrics').textContent=`${d.sections.length} sections · ${d.datasets.length} datasets · rule-based evidence`; let ds=[...new Set(d.sections.map(x=>x.dataset))]; document.getElementById('dataset').innerHTML=ds.map(x=>`<option>${x}</option>`).join(''); render();}
function render(){let q=document.getElementById('search').value.toLowerCase(), ds=document.getElementById('dataset').value; let xs=state.sections.filter(x=>x.dataset===ds&&(`${x.num} ${x.title} ${x.text}`).toLowerCase().includes(q));document.getElementById('sections').innerHTML=xs.map(x=>`<button onclick="selectSection('${x.num}')"><b>§ ${x.num}</b> ${x.title}<br><span class="muted">${x.text.slice(0,90)}…</span></button>`).join('');}
function selectSection(n){let x=state.sections.find(x=>x.num===n&&x.dataset===document.getElementById('dataset').value);state.selected=x;document.getElementById('heading').textContent=`§ ${x.num} — ${x.title}`;document.getElementById('original').textContent=x.text;document.getElementById('proposed').value=x.text;document.getElementById('analysis').style.display='none';}
async function analyse(){if(!state.selected)return;let body={dataset:state.selected.dataset,section:state.selected.num,proposed:document.getElementById('proposed').value,depth:+document.getElementById('depth').value};let r=await fetch('/api/analyse',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(r=>r.json());state.last=r;document.getElementById('analysis').style.display='block';document.getElementById('diff').innerHTML='<h3>Text diff</h3><div class="diff">'+esc(r.diff.join('\\n'))+'</div>';document.getElementById('graph').innerHTML='<b>Graph view</b><br><span class="node">§ '+r.section.num+'</span> '+r.results.map(x=>`<span class="edge">— ${x.relationship} →</span><span class="node">§ ${x.section}</span>`).join('');document.getElementById('results').innerHTML=r.results.map(x=>`<div class="result"><h3>§ ${x.section} — ${x.title}</h3><span class="pill">${x.category}</span><span class="pill">${x.distance} hop${x.distance==1?'':'s'}</span><span class="pill">${x.status}</span><div class="path">Path: ${x.path.join(' → ')}</div><p>“${esc(x.evidence)}”</p><div class="muted">Extraction: ${x.method}. This is a potential connection requiring human review.</div></div>`).join('')||'<p class="muted">No graph relationship was found. The text change is shown above as a review signal.</p>';}
function esc(s){return s.replace(/[&<>]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));}async function downloadReport(){let r=await fetch('/api/report',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(state.last)}),b=await r.blob(),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='statute-ripple-impact-report.html';a.click();}document.getElementById('search').oninput=render;document.getElementById('dataset').onchange=render;boot();
</script></body></html>'''
PAGE = PAGE.replace('<p id="metrics" class="muted"></p>', '<p id="metrics" class="muted"></p><p id="technical" class="muted">Checking graph backend...</p>')
PAGE = PAGE.replace('This tool supports research and navigation. Human legal review is required.', 'This application is a legal research and navigation aid, not legal advice. Graph connections identify potentially relevant provisions and require human verification.')
PAGE = PAGE.replace("; let ds=[...new Set", "; document.getElementById('technical').textContent=`Backend: ${d.backend||'unknown'} · Relate ${d.relate_version||'unavailable'} · Store: store/statute.rl · ${d.node_count||'?'} nodes · ${d.relationship_count||'?'} relationships · ${d.last_query||'not queried'}`; let ds=[...new Set")

class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, code=200):
        raw=json.dumps(obj).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/': raw=POLISHED_PAGE.encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
        elif path=='/api/data':
            d=data(); self.send_json({'sections':d['sections'],'datasets':sorted(set(x['dataset'] for x in d['sections'])),'source_catalog_count':len(source_catalog()),'storage':'relate.rl' if d.get('backend')=='relate' else 'portable-json','backend':d.get('backend'),'relate_version':d.get('relate_version'),'node_count':d.get('node_count'),'relationship_count':d.get('relationship_count'),'last_query':d.get('last_query'),'storage_warning':d.get('storage_warning')})
        elif path=='/api/sources':
            self.send_json(source_catalog())
        elif path=='/api/terms':
            d=data(); ds=parse_qs(urlparse(self.path).query).get('dataset',[None])[0]; self.send_json([v for v in d.get('graph',(None,[],{}))[2].values() if not ds or v.get('dataset')==ds])
        elif path=='/api/hubs':
            d=data(); ds=parse_qs(urlparse(self.path).query).get('dataset',[None])[0]; counts={}
            for e in d.get('graph',(None,[],{}))[1]:
                if e['type']=='REFERS_TO' and (not ds or e.get('dataset')==ds): counts[e['to']]=counts.get(e['to'],0)+1
            self.send_json(sorted([{'section':k,'direct_incoming_references':v} for k,v in counts.items()],key=lambda x:-x['direct_incoming_references']))
        elif path=='/api/simulations':
            self.send_json(json.loads(SIMULATIONS.read_text(encoding='utf-8')) if SIMULATIONS.exists() else [])
        else: self.send_error(404)
    def do_POST(self):
        path=urlparse(self.path).path
        if path=='/api/report':
            body=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))))
            raw=impact_report(body).encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Disposition','attachment; filename=statute-ripple-impact-report.html'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        if path=='/api/simulations':
            body=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))))
            saved=json.loads(SIMULATIONS.read_text(encoding='utf-8')) if SIMULATIONS.exists() else []
            body['id']=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'); body['created_at']=datetime.datetime.now(datetime.timezone.utc).isoformat(); saved.append(body)
            SIMULATIONS.write_text(json.dumps(saved,indent=2),encoding='utf-8'); self.send_json(body,201); return
        if path!='/api/analyse': return self.send_error(404)
        body=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))))
        sections=[x for x in data()['sections'] if x['dataset']==body['dataset']]
        selected=next((x for x in sections if str(x['num'])==str(body['section'])),None)
        if not selected:return self.send_json({'error':'unknown section'},400)
        graph=data().get('graph')
        if graph:
            graph=( {str(x['num']):x for x in sections}, [e for e in graph[1] if e.get('dataset')==body['dataset']], {k:v for k,v in graph[2].items() if v.get('dataset')==body['dataset']})
        results=impact(sections,selected['num'],int(body.get('depth',2)),graph=graph)
        self.send_json({'section':selected,'proposed_text':body.get('proposed',''),'diff':unified_diff(selected['text'],body.get('proposed','')),'results':results,'direct_results':[x for x in results if x['distance']==1 and x['category']!='Shared-definition connection'],'indirect_results':[x for x in results if x['distance']>1],'shared_definition_results':[x for x in results if x['category']=='Shared-definition connection']})

if __name__=='__main__':
    if not STORE.exists():
        print('Missing store/statute.json. Run: python scripts/build_store.py'); sys.exit(1)
    active=data().get('backend')
    print(f'Statute Ripple running at http://127.0.0.1:8000 (backend={active})')
    if active != 'relate': print('WARNING: Relate is unavailable; using the JSON fallback. Results are not Relate query results.')
    port = int(os.environ.get('PORT', '8000'))
    HTTPServer(('0.0.0.0', port),Handler).serve_forever()

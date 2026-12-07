from html import escape

def impact_report(result):
    section=result['section']
    rows=''.join(f"<tr><td>§ {escape(str(x['section']))} — {escape(x['title'])}</td><td>{escape(x['category'])}</td><td>{x['distance']}</td><td>{escape(' → '.join(x['path']))}</td><td>{escape(x['evidence'])}</td></tr>" for x in result.get('results',[]))
    diff='\n'.join(result.get('diff',[]))
    return f'''<!doctype html><meta charset="utf-8"><title>Statute Ripple impact report</title>
<style>body{{font:16px Georgia,serif;max-width:1000px;margin:40px auto;color:#24221e}}h1{{color:#9c3e29}}pre{{background:#f3eee5;padding:14px;white-space:pre-wrap}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:8px;text-align:left;vertical-align:top}}.notice{{border-left:4px solid #b84b2f;padding:10px;background:#faf4ec}}</style>
<h1>Statute Ripple — Impact report</h1><div class="notice"><b>Research aid — human legal review required.</b><br>“Potentially affected” is not a legal conclusion.</div>
<h2>Simulation</h2><p><b>Section:</b> § {escape(str(section['num']))} — {escape(section['title'])}<br><b>Dataset:</b> {escape(section['dataset'])}<br><b>Source:</b> <a href="{escape(section['source_url'])}">{escape(section['source_url'])}</a></p>
<h3>Original text</h3><pre>{escape(section['text'])}</pre><h3>Proposed text</h3><pre>{escape(result.get('proposed_text',''))}</pre><h3>Diff</h3><pre>{escape(diff)}</pre>
<h2>Potentially affected provisions</h2><table><tr><th>Provision</th><th>Relationship</th><th>Hops</th><th>Path</th><th>Evidence sentence</th></tr>{rows}</table>
<h2>Limitations</h2><p>Relationships are extracted with transparent rules and require human review. Extraction accuracy is not the same as legal-impact correctness. This report does not provide legal advice.</p>'''

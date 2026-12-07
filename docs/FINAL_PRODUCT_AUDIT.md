# Statute Ripple — Final Product Audit

Verification date: 7 December 2026

## What was improved

- Replaced the single-card page with a responsive editorial research workspace while preserving the existing Python HTTP/API architecture.
- Added a dashboard hero, backend status metrics, dataset selector, searchable provision list, recent simulations, and an “How it works” explanation.
- Split results into direct connections, indirect dependency paths, and shared definitions.
- Added an evidence inspector showing relationship type, path, exact source sentence, section text, method, and review status.
- Added a graph view centered on the amended section and populated from actual analysis results.
- Added explicit Relate, version, node-count, relationship-count, store-path, and last-query visibility.
- Improved reports to include proposed wording as well as original wording, diff, evidence, provenance, and disclaimer.
- Added a regression test for the fallback contract and normalized string/Path store inputs.
- Prepared the deterministic demo and submission materials already documented in `docs/demo-script.md`, `docs/screenshot-checklist.md`, and `docs/devpost-description.md`.

## Verification results

The clean native run installed `relate-db==1.5.0`, rebuilt the store, executed the Relate verification script, ran the full tests, started the app, executed the Section 3 demo, and exported a report.

- Relate backend: active
- Relate version: 1.5.0
- Nodes: 9
- Relationships: 13
- Native tests: 11 passed, 0 failed
- Benchmark: 6 manually verified examples; 6 TP, 0 FP, 0 FN; precision 1.0; recall 1.0
- Served UI: HTTP 200; polished UI markers present
- Section 3 demo: 1 direct result and 1 indirect result
- Report export: HTTP 200
- Saved simulations: previously verified across application restart

The JSON fallback was also checked independently. It reports `backend=json` and the warning `Relate client unavailable; using the readable JSON export.` It does not claim Relate query results.

## Exact commands

For a clean writable Python environment:

```powershell
python -m pip install -r requirements.txt
python scripts\build_store.py
python scripts\verify_relate.py
python -m unittest discover -s tests -v
python -m app.main
```

Open `http://127.0.0.1:8000` and try `fictional-demo`, Section 3, with a changed sentence and depth 3.

## Relate evidence

`scripts/verify_relate.py` executes real queries for section lookup, incoming direct dependencies, variable-length multi-hop paths, and definition users. The app reads those Relate-loaded sections and relationship records through `app/relate_store.py`; `app/queries.py` traverses the supplied Relate graph rather than rebuilding relationships from JSON when the Relate backend is active.

## Deliberately not implemented

- No invented `REPLACES` mappings; verified correspondence data was not available.
- No legal-validity or court-outcome prediction.
- No user accounts or collaboration layer.
- No large benchmark claim; the six-example benchmark remains preliminary.
- No external GitHub, Devpost, topic, or video actions were performed.

## Remaining issues

- Expand the benchmark to 30–50 manually reviewed examples.
- Capture real screenshots and record the 90–120 second demo video.
- Reconfirm source-use terms before publishing the real-UK excerpt.
- Use a writable virtual environment on a clean Windows clone for the standard installation command.


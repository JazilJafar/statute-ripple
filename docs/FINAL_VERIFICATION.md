# Statute Ripple — Final Verification

Verification date: 7 December 2026

## Verdict

The core application is genuinely Relate-backed when `relate-db==1.5.0` is installed. The application opens `store/statute.rl`, reads sections and relationships through Relate queries, and passes the Relate-loaded graph into the amendment impact analysis. JSON remains an explicit recovery path and is reported as `backend=json` when native Relate is unavailable.

The project is ready for a technical hackathon submission. Before publishing, the owner should expand the small benchmark, capture screenshots, record the demo video, confirm source-use terms, and complete GitHub/Devpost account actions.

## Features verified

- Amendment wording editor and original/proposed line diff
- Direct and indirect dependency analysis
- Shared-definition analysis
- Evidence sentences, paths, extraction method, and review status
- Dataset separation between fictional and jurisdiction-specific real records
- Relate technical backend status and graph metrics in `/api/data`
- Saved simulations in `store/simulations.json`
- HTML impact report export
- Section lookup, direct dependency, multi-hop, and definition queries
- Persistent Relate store reopened through a new read-only connection
- Explicit JSON fallback warning when native Relate is unavailable

## Relate verification evidence

The clean verification run installed `relate-db==1.5.0`, rebuilt the store, and ran `scripts/verify_relate.py` against the resulting `.rl` file.

Verified store:

- Path: `store/statute.rl`
- Relate version: `1.5.0`
- Nodes: `15` — 13 `Section` nodes and 2 `Term` nodes
- Relationships: `13` — 6 `REFERS_TO`, 2 `DEFINES`, and 5 `USES`
- `REPLACES`: 0; no unverified replacement mappings were invented

The verification script executed these real Relate queries:

1. Section lookup for fictional-demo Section 3
2. Incoming direct `REFERS_TO` dependencies
3. Variable-length multi-hop `REFERS_TO` paths up to three hops
4. Term definition and usage query through `DEFINES` and `USES`

The application smoke test returned `backend=relate`, `relateVersion=1.5.0`, `nodes=15`, `relationships=13`. The Section 3 demo returned one direct and one indirect result. The HTML report endpoint returned HTTP 200.

The saved-simulation persistence smoke test also passed: simulation `20261207T162213Z` was saved, the app was restarted, and the same simulation was returned by `GET /api/simulations`.

## Tests

The full test suite passed:

```text
Ran 11 tests
OK
```

Coverage includes:

- diff generation
- direct impact
- indirect paths
- shared definitions
- cycles and duplicate-path prevention
- missing references
- overlapping section numbers across Acts
- Relate relationship types and counts
- Relate persistence across a new connection
- impact analysis using the Relate-loaded graph

## Benchmark

The hand-labelled benchmark contains 6 examples, all marked `verified=true` and tied to a dataset and source URL.

```text
sample_size: 6
manually_verified: 6
TP: 6
FP: 0
FN: 0
precision: 1.0
recall: 1.0
```

This is preliminary, not representative accuracy. It contains five fictional deterministic examples and one real-UK cross-reference. The benchmark should be expanded to 30–50 manually reviewed examples before making a broad accuracy claim.

## Real-data demonstration

Real records are kept in separate datasets (`real-uk`, `real-ca`, `real-au`, and `real-us`) and are separate from `fictional-demo`. Each record includes Act title, jurisdiction, source URL, retrieval date, section number, text, and version label.

Sources checked:

- [Road Traffic Regulation Act 1984, section 14](https://www.legislation.gov.uk/ukpga/1984/27/section/14)
- [Road Traffic Regulation Act 1984, section 16](https://www.legislation.gov.uk/ukpga/1984/27/section/16)
- [Road Traffic Regulation Act 1984, section 2](https://www.legislation.gov.uk/ukpga/1984/27/section/2)
- [Road Traffic Regulation Act 1984, section 3](https://www.legislation.gov.uk/ukpga/1984/27/section/3)
- [Canada Criminal Code, section 2.1](https://laws-lois.justice.gc.ca/eng/acts/C-46/page-2.html)
- [Australia Acts Interpretation Act 1901](https://www.legislation.gov.au/C1901A00002)
- [United States Code, Title 18, section 2](https://uscode.house.gov/us/usc/t18/s2/)

The extracted real-data relationship is `Section 16 REFERS_TO Section 14`, supported by the sentence containing “under section 14 of this Act”. The app presents this as an extracted relationship requiring review, not as proof of legal effect.

## Commands

Normal clean-environment commands:

```powershell
python -m pip install -r requirements.txt
python scripts\build_store.py
python scripts\verify_relate.py
python -m unittest discover -s tests -v
python -m app.main
```

Open `http://127.0.0.1:8000` after startup.

On this managed host, the successful native verification used a writable temporary target for the same pinned wheel because the default package location was permission-restricted:

```powershell
python -m pip install --target work\relate_final_20261207d --no-cache-dir relate-db==1.5.0
$env:PYTHONPATH=(Resolve-Path work\relate_final_20261207d).Path
python scripts\build_store.py
python scripts\verify_relate.py
python -m unittest discover -s tests -v
```

## Known issues and remaining work

- The benchmark is too small for a general accuracy claim.
- The real-data sample is intentionally small; source terms and current wording should be rechecked before public release.
- No verified old-to-new correspondence table is included, so no `REPLACES` edges are present.
- Screenshots, demo video, GitHub topics, public repository publication, and Devpost submission require external account actions.
- The application is a legal research and navigation aid, not legal advice. Every potentially affected result requires human verification.


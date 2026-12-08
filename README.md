# Statute Ripple
One change. A thousand connections.

Statute Ripple is an evidence-first legal-dependency research aid. It lets a researcher select a provision, propose revised wording, inspect a text diff, and trace potentially affected provisions through a persistent graph. It is not legal advice and does not determine legal validity or legal effect.

## Architecture

JSONL source records are imported into a persistent Relate single-file store. The query layer reads sections and relationships from Relate, then performs bounded incoming-edge traversal for impact analysis. The browser UI and HTML report consume the same query results.

Relate is necessary because the product depends on durable, inspectable graph relationships: references, definitions, term usage, and verified replacement mappings. A JSON export is kept only as a readable recovery path; it is not described as a Relate result.

## Graph schema

Nodes include `Section` and `Term`. Section properties include dataset, Act ID, section number, title, text, source URL, retrieval date, and version.

Relationships include:

- `Section -[:REFERS_TO]-> Section`: explicit section cross-reference
- `Section -[:DEFINES]-> Term`: quoted definition
- `Section -[:USES]-> Term`: use of a defined term
- `Section -[:REPLACES]-> Section`: reserved for verified correspondence mappings; none are invented in the current dataset

Relationship properties retain the evidence sentence, extraction method, and verification status. Direction is from the referencing section to the referenced section, so impact traversal follows incoming `REFERS_TO` edges.

## Installation and store creation

Requires Python 3.10+; the verified run used Python 3.14.4.

```powershell
python -m pip install -r requirements.txt
python scripts\build_store.py
```

`requirements.txt` pins `relate-db==1.5.0`. The build creates `store/statute.rl` and also writes the readable `store/statute.json` export. If the native client is unavailable, the build preserves any existing `.rl` file and reports that only JSON was rebuilt; it does not claim native Relate success.

The managed desktop Python installation used for this verification rejected a global package write, so the successful verification installed the same pinned wheel into a project-local runtime with the configured bundled Python. A clean clone with a writable virtual environment can use the commands above directly.

## Running and verifying

```powershell
python -m unittest discover -s tests -v
python -m app.main
```

Open http://127.0.0.1:8000. On startup, the console reports `backend=relate` or prints a JSON-fallback warning. The `/api/data` response exposes the active backend and Relate version.

The verified native run reported:

- 99 Relate nodes: 97 sections and 2 terms
- 19 Relate relationships: 12 `REFERS_TO`, 2 `DEFINES`, and 5 `USES`
- Relate version 1.5.0

## Amendment simulator

1. Choose `fictional-demo`, `real-uk`, `real-ca`, `real-au`, `real-us`, or `real-in` (India).
2. Select a section and edit the proposed wording.
3. Choose traversal depth from 1 to 4.
4. Run the analysis.
5. Review the diff, direct and indirect paths, shared-definition results, evidence sentence, hop count, extraction method, and review status.
6. Download the HTML report or save the simulation through the UI/API.

The graph result is loaded from Relate when `backend=relate`. A textual change without a graph relationship is shown as a review signal, not as proof of downstream legal impact.

## API checks

- `GET /api/data`: sections, datasets, active backend, and Relate version
- `POST /api/analyse`: diff and Relate-backed impact results
- `GET /api/terms?dataset=fictional-demo`: definitions and term metadata
- `GET /api/hubs?dataset=fictional-demo`: direct incoming-reference counts
- `GET/POST /api/simulations`: saved simulations
- `POST /api/report`: downloadable HTML report

## Data sources

`data/sample_sections.jsonl` is fictional Sample Road Act content. `data/real_act_sections.jsonl` contains 92 curated official excerpts kept in separate jurisdiction datasets, including the new `real-in` India dataset. `data/source_catalog.jsonl` contains additional catalogue-only links that are not imported into the graph until their text is reviewed:

- [Road Traffic Regulation Act 1984, section 14](https://www.legislation.gov.uk/ukpga/1984/27/section/14)
- [Road Traffic Regulation Act 1984, section 16](https://www.legislation.gov.uk/ukpga/1984/27/section/16)
- [Road Traffic Regulation Act 1984, section 2](https://www.legislation.gov.uk/ukpga/1984/27/section/2)
- [Road Traffic Regulation Act 1984, section 3](https://www.legislation.gov.uk/ukpga/1984/27/section/3)
- [Canada Criminal Code, section 2.1](https://laws-lois.justice.gc.ca/eng/acts/C-46/page-2.html)
- [Australia Acts Interpretation Act 1901](https://www.legislation.gov.au/C1901A00002)
- [United States Code, Title 18, section 2](https://uscode.house.gov/us/usc/t18/s2/)
- [Equality Act 2010, sections 13 and 19](https://www.legislation.gov.uk/ukpga/2010/15/section/13)
- [Human Rights Act 1998, section 6](https://www.legislation.gov.uk/ukpga/1998/42/section/6)
- [Freedom of Information Act 2000, section 1](https://www.legislation.gov.uk/ukpga/2000/36/section/1)
- [Data Protection Act 2018, section 4](https://www.legislation.gov.uk/ukpga/2018/12/section/4)
- [Canadian Charter of Rights and Freedoms, sections 1, 2, 7, and 15](https://laws-lois.justice.gc.ca/eng/const/page-12.html)
- [Acts Interpretation Act 1901, sections 15AA and 15AB](https://www.legislation.gov.au/C1901A00002/2026-03-28/2026-03-28/text/original/epub/OEBPS/document_1/document_1.html)
- [United States Code, Title 18, sections 3, 4, and 5](https://uscode.house.gov/us/usc/t18/s3/)
- [Constitution of India, Articles 14–37](https://www.indiacode.nic.in/bitstream/123456789/19150/1/constitution_of_india.pdf)

Each imported record stores the dataset label, Act title, jurisdiction, source URL, retrieval date, section number, source text, and version label. Confirm current wording and usage terms before public submission.

## Tests and benchmark

The full test suite currently passes 11 tests. It covers direct impact, indirect paths, shared definitions, cycles, duplicate-path control, missing references, overlapping section numbers across Acts, Relate node/relationship counts, Relate persistence across new connections, use of the Relate-loaded graph, explicit fallback status, and the polished UI/report contract.

The benchmark command is:

```powershell
python scripts\evaluate_extractor.py
```

The current hand-labelled benchmark contains 6 manually verified examples. The latest evaluation returned 6 true positives, 7 false positives, and 0 false negatives, yielding precision 0.46153846153846156 and recall 1.0 for this tiny sample. This is incomplete and must not be presented as representative accuracy. Expand it to 30–50 manually reviewed examples before submission.

This remains a preliminary benchmark.

## Demo

See [docs/demo-script.md](docs/demo-script.md) for the 90-second walkthrough and [docs/architecture.md](docs/architecture.md) for implementation details.

## Screenshots and submission materials

Use [docs/screenshot-checklist.md](docs/screenshot-checklist.md) to capture evidence from the working application. The concise [Devpost description](docs/devpost-description.md) and [GitHub submission checklist](docs/github-submission-checklist.md) are ready for final account-level actions.

## Known limitations and submission blockers

- The extractor is conservative and rule-based; unusual references may be missed.
- The current benchmark is too small for a broad accuracy claim.
- No `REPLACES` mappings are included without verified correspondence data.
- Real-source licensing and current wording require final human verification.
- GitHub topic setup, public repository publication, demo video, and Devpost submission require external account actions.
- Human legal review is required for every potential-impact result.

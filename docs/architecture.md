# Architecture

The importer reads labelled JSONL provisions, extracts explicit section references and quoted definitions, and writes a persistent Relate `.rl` graph when the verified `relate-db` client is available. The readable JSON export remains as a deterministic recovery path.

The web service keeps query logic in `app/queries.py`. The simulator returns a diff plus bounded incoming reference paths, shared-definition paths, evidence sentences, extraction method, and review status. Report generation is isolated in `app/reports.py`.

Relationship direction is `Section -> Section` for `REFERS_TO`: if section 5 says “subject to section 3”, the edge is `5 -> 3`. Impact traversal follows incoming edges from the changed provision.


# Statute Ripple — One change. A thousand connections.

Legislation is a connected system. A small amendment can affect other provisions through cross-references, shared definitions, and dependency chains that are difficult to inspect by searching plain text.

Statute Ripple is a legal-dependency explorer and amendment-impact simulator. Choose a provision, propose revised wording, and inspect the graph paths that connect it to potentially relevant sections and terms. The interface shows the text diff, direct and indirect paths, exact evidence sentences, source provenance, verification status, and a downloadable impact report.

## Why Relate matters

Relate is the persistent graph backend, not a decorative integration. It stores the sections, terms, evidence-bearing relationships, and provenance in one inspectable `.rl` store. The simulator reads Relate-backed section and relationship queries before traversing incoming dependencies. This makes multi-hop paths, shared definitions, and evidence paths explicit and reproducible instead of relying on disconnected text search.

## What is connected

Sections connect to other sections through `REFERS_TO`, to terms through `DEFINES` and `USES`, and to verified old/new provisions through `REPLACES` when correspondence evidence exists. Every extracted edge carries an evidence sentence, extraction method, and review status.

## Trust and limits

Statute Ripple reports potentially relevant provisions; it does not decide whether an amendment is legally valid or legally effective. Fictional demo data and labelled UK source excerpts are kept separate. The current benchmark has 6 manually verified examples, so it is a reproducibility check rather than a broad accuracy claim.


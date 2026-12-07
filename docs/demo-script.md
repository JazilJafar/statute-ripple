# 90–120 second demo script

## 0–10 seconds: the problem

“A small amendment can affect provisions elsewhere through references and shared definitions. Statute Ripple makes those connections inspectable.”

## 10–25 seconds: open the real graph

Run `python scripts\verify_relate.py` to show a section lookup, direct dependency query, multi-hop query, definition query, and the persistent `.rl` store counts. Then open the app and point to the Relate connection panel: backend, version, store path, node count, relationship count, and last query.

## 25–50 seconds: What If?

Select `fictional-demo`, open Section 3, change one sentence in the proposed wording, and run the analysis. Show the original/proposed diff and the bounded traversal depth.

## 50–75 seconds: evidence

Open the affected Section 2 result. Show its relationship label, hop count, exact evidence sentence, full path, extraction method, and verification status. Explain that every result is potentially relevant and requires human verification.

## 75–95 seconds: graph and report

Show the graph result, then download the HTML impact report. Point out the original text, proposed text, diff, evidence paths, source URL, and disclaimer.

## 95–120 seconds: reproducibility

Show `store/statute.rl`, the README rebuild command, and the test result. End with: “Statute Ripple does not replace legal judgement. It makes the connections behind that judgement visible.”

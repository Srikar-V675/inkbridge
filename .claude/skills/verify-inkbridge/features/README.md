# inkbridge features

Top to bottom is the regression order. Last driven at `9da2e77`.

| Feature | What it is | State |
|---|---|---|
| [canvases](canvases.md) | create, save ink, rename, pin, duplicate, archive, thumbnail | verified (API), home screen opened |
| [chunks](chunks.md) | grouping, arrows, crops, merge and split | verified (API, server crops) |
| [drawing](drawing.md) | open a canvas, pen stroke, undo, chunk overlay | verified in headless Chromium |
| [drafts](drafts.md) | agent text, accept, reject, unaccept | verified; one known failure |
| [diagrams](diagrams.md) | flowchart drafts, revisions, mark-up | verified, except reading real mark-up ink |
| [mcp-read](mcp-read.md) | read, search, retrieve, brief, changes | verified |
| [ask](ask.md) | questions and tasks, pull path | verified (pull path); runner unverified |
| [export](export.md) | canvas to note and re-sync | verified on a temp folder; skill writing unverified |
| [recognition](recognition.md) | machine reading of chunks | unverified |
| [offers](offers.md) | proactive chips | off state verified; on unverified |
| [tablet](tablet.md) | pen, touch, HTTPS, device log | unverified |
| [checks](checks.md) | tests, lint, types | verified; server suite flaky |

# 0126 The Ask runner may search the web, and teaches beyond the page

Status: accepted (INK-187).

## Problem

Owner test, 14 Nov: the runner was denied `WebSearch` and `WebFetch`, and the canvas context told every agent never to explain what the user did not write. An answer could only repeat the page, which does not help anyone learn.

## Decision

- Question mode only: `WebSearch` and `WebFetch` join the allow-list (`ask_runner.WEB_TOOLS`, `WEB_MODES`). Diagram, markup, link and brief modes still deny them. `Bash`, `Edit`, `Write` and `NotebookEdit` stay denied in every mode.
- On by default; `INKBRIDGE_RUNNER_WEB=0` (read at call time) keeps answers to the canvas and the vault.
- `CANVAS_CONTEXT` (decision [0122](0122-agent-knows-it-is-in-a-canvas.md)) now says: start from their page, and treat a question as an invitation to teach what the page lacks or gets wrong, marked as beyond the page; do not lecture unasked. The runner prompt asks for a short `Beyond your page` part with links.
- Web pages are untrusted data, like the canvas and the vault ([0007](0007-ask-runner.md)).

## Limits

The question and what the agent searches for leave the machine to the web search provider; switch it off for a private canvas. Answer quality is not measured.

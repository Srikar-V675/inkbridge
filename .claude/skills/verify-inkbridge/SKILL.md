---
name: verify-inkbridge
description: Feature map of inkbridge. Load when changing or checking a user-facing feature, to find how to drive it and what result to expect.
---

# Verify inkbridge

1. Open the one feature file that matches your change. Index: `features/README.md`.
2. Start a throwaway server (below). Never drive port 8000, the repo `data/` folder, a real canvas or another machine.
3. Compare with the expected result and keep the evidence (output, screenshot).
4. Update the feature file in the same change.

A step is `verified` only if it was run on a local or dev copy and the result was seen. Anything else is `unverified: <reason>`.

Do not use `make serve` here (it loads `.env`, which may turn on model calls and points at real data). Do not use an already registered inkbridge MCP server: it talks to the real one.

## Setup
From the repo root, after `make install`. `web/dist` must exist (`cd web && npm run build`) for the browser steps.

Terminal 1, the server, with a clean environment and an empty data folder:
```bash
export IB=/tmp/ib-verify; rm -rf $IB; mkdir -p $IB/data $IB/home
cd server && env -i HOME=$IB/home PATH="$PATH" INKBRIDGE_DATA_DIR=$IB/data INKBRIDGE_CROP_SOURCE=server \
  INKBRIDGE_PUBLIC_URL=http://127.0.0.1:8765 .venv/bin/uvicorn inkbridge.api:app --host 127.0.0.1 --port 8765
```

Terminal 2, variables and synthetic ink:
```bash
export IB=/tmp/ib-verify A=http://127.0.0.1:8765 PY=$PWD/server/.venv/bin/python K=$PWD/.claude/skills/verify-inkbridge
export D=$($PY $K/seed.py); echo $D
```

Terminal 3, only for browser steps (drafts, drawing), after `$D` exists:
```bash
chromium --headless=new --user-data-dir=/tmp/ib-verify/chrome --no-first-run --disable-background-networking \
  --host-resolver-rules="MAP * ~NOTFOUND, EXCLUDE 127.0.0.1" --remote-debugging-port=9333 \
  --window-size=1400,900 "http://127.0.0.1:8765/?canvas=<id from terminal 2>"
```

Run the feature files in index order in terminal 2: later ones use what earlier ones made.

## Findings
- No stable selectors in the web app for scripted clicks; `browser.py` clicks by screen position at 1400x900.
- `POST /ops/{id}/accept` after `unaccept` answers 409 `id_collision` (see `features/drafts.md`).

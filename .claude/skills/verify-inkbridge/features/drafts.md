# Drafts

**What:** agent text waits on the canvas for Accept or Reject.
**Reach:** MCP `write_text`, or `POST /documents/{id}/ops`. Needs the canvas open in a browser.
**State:** verified (headless Chromium, API, one click on the Accept pill). Accept all, Reject all, Undo toast: unverified: not clicked. Accept after unaccept: failed.

## Drive
```bash
$PY $K/browser.py nav "$A/?canvas=$D"
op() { curl -s -X POST $A/documents/$D/ops -H 'content-type: application/json' -d "{\"type\":\"write_text\",\"payload\":{\"text\":\"$1\"}}" | $PY -c 'import json,sys;print(json.load(sys.stdin)["id"])'; }
O=$(op "draft about zebras"); sleep 4; curl -s $A/ops/$O | head -c 120; echo
curl -s -X POST $A/ops/$O/accept -H 'content-type: application/json' -d '{}' | head -c 120; echo
curl -s -X POST $A/ops/$O/unaccept | head -c 120; echo
curl -s -X POST $A/ops/$O/accept -H 'content-type: application/json' -d '{}' | head -c 120; echo
R=$(op "no"); sleep 4; curl -s -X POST $A/ops/$R/reject | head -c 120; echo
curl -s -X POST $A/documents/$D/ops -H 'content-type: application/json' -d '{"type":"write_text","payload":{"text":"x","id":"a0"}}'; echo
O2=$(op "kept zebras"); sleep 4; curl -s -X POST $A/ops/$O2/accept -H 'content-type: application/json' -d '{}' | head -c 120; echo
```

## Expect
- Status `placed`, then `accepted`, then `placed` after unaccept.
- Naming an existing element id: refused with `existing_element_id`.
- Second accept: today 409 `id_collision`. This is a bug: the removed elements stay as deleted rows and the accept check counts them.

## Gotchas
- Without an open canvas the op stays `pending`.
- With only a few strokes far apart and no anchor, the draft text comes out very large.

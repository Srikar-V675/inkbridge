# Canvases and saving

**What:** many canvases; ink saved element by element.
**Reach:** home at `/`, one canvas at `/?canvas=<id>`.
**State:** verified (API calls, home screen text in headless Chromium). Renaming and archiving from the home screen: unverified: not clicked.

## Drive
```bash
curl -s -X PATCH $A/documents/$D -H 'content-type: application/json' -d '{"title":"renamed","pinned":true}'; echo
C=$(curl -s -X POST $A/documents/$D/duplicate | $PY -c 'import json,sys;print(json.load(sys.stdin)["id"])')
curl -s -X PATCH $A/documents/$C -H 'content-type: application/json' -d '{"archived":true}'; echo
curl -s "$A/documents"; echo
curl -s "$A/documents?archived=true"; echo
curl -s -o $IB/thumb.png -w '%{http_code} %{content_type}\n' $A/documents/$D/thumbnail
curl -s "$A/documents/$D/elements?since=0" | head -c 200; echo
curl -s -X POST $A/documents/$D/elements -H 'content-type: application/json' \
  -d '{"device":"x","batch":1,"elements":[{"id":"d0","type":"freedraw","version":1,"versionNonce":1,"customData":{"draft":true}}]}'; echo
```

## Expect
- `pinned` true; the copy shows up only with `archived=true`.
- Thumbnail `200 image/png`.
- The draft flagged element is refused (422, `refused`).
- Repeating a `(device, batch)` save returns the same `seq`.

## Gotchas
- `GET /documents` always includes the `default` canvas.

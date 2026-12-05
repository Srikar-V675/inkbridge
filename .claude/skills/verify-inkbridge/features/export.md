# Export to a note

**What:** a note with one marked block per chunk, re-export rewrites only changed blocks.
**Reach:** the `inkbridge-export` skill, helper `skills/inkbridge-export/scripts/inknote.py`.
**State:** verified on a temp folder: `canvas`, `crops`, `new`, `validate --strict`, `sync`, `plan`, `apply`, `rules`, `learn` runs. Conflict callout on an edited block, learned rule proposals, and an agent running the whole skill: unverified: not driven.

## Drive
```bash
H=skills/inkbridge-export/scripts/inknote.py; V=$IB/notes; mkdir -p $V
$PY $H canvas --api $A --document $D > $V/canvas.json
bodies() { $PY -c "import json;d=json.load(open('$V/canvas.json'));json.dump({c['id']:'$1 '+c['id'] for c in d['chunks']},open('$V/bodies.json','w'))"; }
bodies first; printf '## Summary\n\nSynthetic.\n' > $V/written.md
$PY $H new $V/canvas.json $V/bodies.json --note $V/written.md --title Throwaway --summary synthetic --vault $V --out $V/note.md
$PY $H validate $V/note.md --strict
$PY - <<'PY'
import json, os, urllib.request
A, D = os.environ["A"], os.environ["D"]
def get(p): return json.load(urllib.request.urlopen(A + p))
chunk = max((c for c in get(f"/documents/{D}/chunks")["chunks"] if c["source"] is None and c["element_ids"][0].startswith("a")), key=lambda c: len(c["element_ids"]))
e = next(e for e in get(f"/documents/{D}/elements?since=0")["elements"] if e["id"] == chunk["element_ids"][-1])
body = {"device": "export", "batch": 1, "elements": [{**e, "id": "late1", "x": e["x"] + 30}]}
urllib.request.urlopen(urllib.request.Request(f"{A}/documents/{D}/elements", json.dumps(body).encode(), {"content-type": "application/json"}))
PY
$PY $H sync $V/note.md --api $A --wait 1 > $V/sync.json; cat $V/sync.json
$PY $H canvas --api $A --document $D > $V/canvas.json; bodies second
$PY $H plan $V/note.md $V/sync.json
$PY $H apply $V/note.md $V/sync.json $V/canvas.json $V/bodies.json --vault $V
$PY $H validate $V/note.md --strict; grep -c 'second ' $V/note.md
$PY $H crops $V/canvas.json --vault $V --api $A
$PY $H rules --vault $V; $PY $H learn $V/note.md --vault $V
```

## Expect
- `validate` prints `"valid": true` both times.
- After the new stroke, `sync` lists something under `changed`, `replaced` or `new`, and only those blocks get new text.

## Gotchas
- A chunk that was merged or split by hand does not absorb new ink; it appears as `new`.
- Always pass `--vault` a temp folder when testing.

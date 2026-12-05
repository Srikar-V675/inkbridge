# Drawing in the browser

**What:** open a canvas, draw, undo, see chunk tabs.
**Reach:** `/?canvas=<id>`.
**State:** verified in headless Chromium with a synthetic pen pointer. Eraser, highlighter, shapes, text, lasso, zoom: unverified: not driven.

## Drive
```bash
$PY $K/browser.py nav "$A/?canvas=$D"
count() { curl -s $A/documents/$D | $PY -c 'import json,sys;print(json.load(sys.stdin)["element_count"])'; }
count; $PY $K/browser.py draw 300 600; count
$PY $K/browser.py click 46 583; sleep 3; count      # rail undo
$PY $K/browser.py click 1229 32                      # Chunks button
$PY $K/browser.py shot $IB/canvas.png
$PY $K/browser.py eval 'document.body.innerText'
```

## Expect
- The count goes up by one after the stroke and back after undo.
- The screenshot shows the ink and chunk tabs; the page text includes `Merge chunks`.

## Gotchas
- Click positions assume a 1400x900 window.

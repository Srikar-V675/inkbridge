# Diagrams

**What:** Mermaid flowcharts as drafts, revisions, mark-up read back.
**Reach:** MCP `draw_diagram`, `edit_diagram`, `get_markup`. Needs an open canvas.
**State:** verified (headless Chromium converts Mermaid). `get_markup` with new ink over the diagram: unverified: run with no mark-up only. `sketch_to_diagram` prompt: unverified: needs a model.

## Drive
```bash
$PY $K/browser.py nav "$A/?canvas=$D"
cat > $IB/diagram.py <<'PY'
import asyncio, json, os, sys, urllib.request
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
A, D = os.environ["A"], os.environ["D"]
def accept(op):
    req = urllib.request.Request(f"{A}/ops/{op}/accept", b"{}", {"content-type": "application/json"})
    print("accept", urllib.request.urlopen(req).status)
async def main():
    p = StdioServerParameters(command=sys.argv[1], env={**os.environ, "INKBRIDGE_API_URL": A, "INKBRIDGE_DOCUMENT": D})
    async with stdio_client(p) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        async def call(name, **a):
            res = await s.call_tool(name, a)
            print(name, res.is_error, res.content[0].text)
            return res.content[0].text
        one = json.loads(await call("draw_diagram", source="flowchart LR\n X[one]-->Y[two]", wait_seconds=20))
        accept(one["op_id"])
        two = json.loads(await call("edit_diagram", diagram_id=one["diagram_id"], source="flowchart LR\n X[one]-->Y[two]-->Z[three]", wait_seconds=20))
        accept(two["op_id"])
        await call("get_markup", diagram_id=one["diagram_id"])
asyncio.run(main())
PY
$PY $IB/diagram.py $PWD/server/.venv/bin/inkbridge-mcp 2>$IB/diagram.err
```

## Expect
- Both ops reach `placed`, both accepts `200`, `get_markup` reports version 2 with empty `ink_ids`.

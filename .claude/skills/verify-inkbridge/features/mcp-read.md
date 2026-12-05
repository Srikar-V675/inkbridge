# MCP reading and memory

**What:** the tools an agent uses to read a canvas.
**Reach:** `inkbridge-mcp` over stdio.
**State:** verified: 20 tools listed; `read_canvas`, `get_region`, `list_regions`, `search`, `retrieve`, `get_subgraph`, `canvas_components`, `what_changed`, `set_canvas_brief` called. `check_sync`, `create_canvas` and `write_text` were called once on the same kind of throwaway server, outside the block below. `retrieve` with `scope=all`: unverified: not called.

## Drive
```bash
env INKBRIDGE_API_URL=$A server/.venv/bin/inkbridge-mcp-smoke
cat > $IB/read.py <<'PY'
import asyncio, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    env = {**os.environ, "INKBRIDGE_API_URL": os.environ["A"], "INKBRIDGE_DOCUMENT": os.environ["D"]}
    async with stdio_client(StdioServerParameters(command=sys.argv[1], env=env)) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        print(len((await s.list_tools()).tools), "tools")
        for name, args in [("what_changed", {"mark_seen": True}), ("set_canvas_brief", {"brief": "test"}),
                           ("read_canvas", {}), ("search", {"query": "zebra"}), ("retrieve", {"query": "zebras"}),
                           ("canvas_components", {}), ("list_regions", {})]:
            res = await s.call_tool(name, args)
            print(name, res.is_error, getattr(res.content[0], "text", "")[:200])
asyncio.run(main())
PY
$PY $IB/read.py $PWD/server/.venv/bin/inkbridge-mcp 2>$IB/read.err
```

## Expect
- Smoke lines say `PASS`.
- No call reports an error; `search` finds the accepted draft from `drafts.md`.

## Gotchas
- Only chunks with a reading are searchable. Without a reader that means accepted agent text and answered questions.

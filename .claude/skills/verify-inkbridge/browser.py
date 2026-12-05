"""Drive a headless Chromium on debug port 9333: shot FILE | eval JS | nav URL | draw X Y | click X Y

Run with server/.venv/bin/python (needs websockets). draw sends a pen stroke."""

import asyncio
import base64
import json
import sys
import urllib.request

import websockets


async def main(cmd, *a):
    pages = json.load(urllib.request.urlopen("http://127.0.0.1:9333/json"))
    url = next(p for p in pages if p["type"] == "page")["webSocketDebuggerUrl"]
    async with websockets.connect(url, max_size=None) as ws:
        n = 0

        async def call(method, **params):
            nonlocal n
            n += 1
            await ws.send(json.dumps({"id": n, "method": method, "params": params}))
            while True:
                m = json.loads(await ws.recv())
                if m.get("id") == n:
                    return m.get("result", m)

        async def mouse(t, x, y, buttons=0, **kw):
            await call("Input.dispatchMouseEvent", type=t, x=x, y=y, buttons=buttons, **kw)

        if cmd == "shot":
            r = await call("Page.captureScreenshot")
            open(a[0], "wb").write(base64.b64decode(r["data"]))
        elif cmd == "eval":
            r = await call("Runtime.evaluate", expression=a[0], returnByValue=True, awaitPromise=True)
            print(r.get("result", {}).get("value", r))
        elif cmd == "nav":
            await call("Page.navigate", url=a[0])
            await asyncio.sleep(3)
        elif cmd == "draw":
            x, y = float(a[0]), float(a[1])
            pen = dict(pointerType="pen", button="left", force=0.5)
            await mouse("mousePressed", x, y, 1, clickCount=1, **pen)
            for i in range(1, 30):
                await mouse("mouseMoved", x + 3 * i, y + 15 * (i % 6) / 6, 1, **pen)
                await asyncio.sleep(0.01)
            await mouse("mouseReleased", x + 90, y, 0, clickCount=1, **pen)
            await asyncio.sleep(3)
        elif cmd == "click":
            x, y = float(a[0]), float(a[1])
            await mouse("mousePressed", x, y, 1, button="left", clickCount=1)
            await mouse("mouseReleased", x, y, 0, button="left", clickCount=1)
            await asyncio.sleep(1.5)


asyncio.run(main(*sys.argv[1:]))

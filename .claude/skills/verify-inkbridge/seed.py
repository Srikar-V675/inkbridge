"""Create a canvas with synthetic ink (two clusters joined by an arrow) and print its id.

Only for a throwaway server: refuses the default port 8000.
"""

import json
import math
import os
import sys
import urllib.request

API = os.environ.get("A", "http://127.0.0.1:8765")
if API.rstrip("/").endswith(":8000"):
    sys.exit("refusing port 8000: point A at a throwaway server")


def post(path, body):
    req = urllib.request.Request(API + path, json.dumps(body).encode(), {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def element(i, kind, x, y, w, h, **extra):
    return dict(id=i, type=kind, x=x, y=y, width=w, height=h, angle=0, strokeColor="#1e1e1e",
                backgroundColor="transparent", fillStyle="solid", strokeWidth=1, strokeStyle="solid",
                roughness=0, opacity=100, groupIds=[], frameId=None, roundness=None, seed=1, version=1,
                versionNonce=1, isDeleted=False, boundElements=None, updated=1, link=None,
                locked=False, **extra)


def stroke(i, x, y):
    points = [[22 * t / 20, 13 + 13 * math.sin(t)] for t in range(21)]
    return element(i, "freedraw", x, y, 22, 26, points=points, pressures=[0.5] * 21, simulatePressure=False)


ink = [stroke(f"a{n}", 100 + 30 * n, 100) for n in range(5)]
ink += [stroke(f"b{n}", 800 + 30 * n, 100) for n in range(5)]
ink.append(element("arrow1", "arrow", 270, 113, 510, 0, points=[[0, 0], [510, 0]], startBinding=None,
                   endBinding=None, startArrowhead=None, endArrowhead="arrow"))
doc = post("/documents", {"title": "throwaway"})["id"]
post(f"/documents/{doc}/elements", {"device": "seed", "batch": 1, "elements": ink})
print(doc)

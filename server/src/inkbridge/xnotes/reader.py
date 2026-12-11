"""Read a xnotes .xnote or .xcanvas file into Excalidraw freedraw elements (INK-182).

Written from the file format (zip with manifest.json; strokes carry samples, a config and cuts),
not copied from the xnotes source. Read-only: the zip is opened, the manifest is read, nothing is
extracted or written. Input is untrusted, so every size is capped and every odd value is refused.
"""

import hashlib
import json
import math
import os
import zipfile
import zlib
from typing import Any

MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_MANIFEST_BYTES = 32 * 1024 * 1024  # uncompressed; read in chunks so a lying header cannot bite
MAX_ENTRIES = 10_000
MAX_PAGES = 2_000
MAX_STROKES = 50_000  # the server rejects a scene with more elements (api MAX_ELEMENTS)
MAX_POINTS_PER_STROKE = 100_000
MAX_POINTS_TOTAL = 2_000_000
MAX_NESTING = 64
GEOMETRY = (
    "x",
    "y",
    "points",
    "pressures",
    "strokeWidth",
    "strokeColor",
    "opacity",
)  # what a re-import may refresh
PAGE_GAP = 40.0  # px between pages stacked on one canvas (our choice, not the file's)
MAX_PAGE_PX = 100_000  # a taller page is refused: stacking absurd heights overflows to infinity
MAX_COORD = 1_000_000.0  # a stroke further than this from the origin is skipped


class ReadError(Exception):
    """The file is not a readable xnotes file, or it breaks a limit. The message is safe to log."""


def _reject_constant(name: str) -> None:
    raise ValueError("non-finite number " + name)


def _num(v: Any, default: float | None = None) -> float | None:
    """v as a finite float, else default. bool is not a number here."""
    if isinstance(v, bool) or not isinstance(v, int | float):
        return default
    try:
        f = float(v)  # huge ints overflow here
    except OverflowError:
        return default
    return f if math.isfinite(f) else default


def _manifest_bytes(path: str) -> bytes:
    try:
        size = os.path.getsize(path)
    except OSError as e:
        raise ReadError(f"cannot read file: {e.strerror}") from None
    if size > MAX_FILE_BYTES:
        raise ReadError(f"file larger than {MAX_FILE_BYTES} bytes")
    try:
        with zipfile.ZipFile(path) as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ENTRIES:
                raise ReadError("too many zip entries")
            seen: set[str] = set()
            for info in infos:
                name = info.filename
                parts = name.split("/")
                if name in seen:
                    raise ReadError("duplicate zip entry")
                seen.add(name)
                if name.startswith("/") or "\\" in name or ".." in parts or ":" in parts[0]:
                    raise ReadError("unsafe zip entry name")
            try:
                info = zf.getinfo("manifest.json")
            except KeyError:
                raise ReadError("no manifest.json in zip") from None
            if info.flag_bits & 0x1:
                raise ReadError("encrypted manifest")
            buf = bytearray()
            with zf.open(info) as f:
                while chunk := f.read(65536):
                    buf += chunk
                    if len(buf) > MAX_MANIFEST_BYTES:
                        raise ReadError(f"manifest larger than {MAX_MANIFEST_BYTES} bytes")
            return bytes(buf)
    except (
        zipfile.BadZipFile,
        zlib.error,
        EOFError,
        NotImplementedError,
        RuntimeError,
        OSError,
    ) as e:
        raise ReadError(f"not a readable zip: {type(e).__name__}") from None


def _manifest(raw: bytes) -> dict:
    try:
        doc = json.loads(raw.decode("utf-8"), parse_constant=_reject_constant)
    except (UnicodeDecodeError, ValueError, RecursionError, MemoryError):
        raise ReadError("manifest is not valid JSON") from None
    if not isinstance(doc, dict):
        raise ReadError("manifest is not a JSON object")
    return doc


def _colour(rgba: Any) -> tuple[str, int]:
    """rgba is [r, g, b, a] with 0..255 values. Returns (hex colour, opacity 0..100)."""
    if not isinstance(rgba, list) or len(rgba) not in (3, 4):
        return "#000000", 100
    vals = []
    for v in rgba:
        n = _num(v)
        if n is None:
            return "#000000", 100
        vals.append(min(255, max(0, round(n))))
    alpha = vals[3] if len(vals) == 4 else 255
    return "#{:02x}{:02x}{:02x}".format(*vals[:3]), round(alpha / 255 * 100)


def _cut_edges(raw: Any) -> list[tuple[float, float, float, float]]:
    """Cuts are [x, y, nx, ny]; a zero normal is dropped and the rest are normalised."""
    edges = []
    if not isinstance(raw, list):
        return edges
    for c in raw:
        if not isinstance(c, list) or len(c) < 4:
            continue
        x, y, nx, ny = (_num(v) for v in c[:4])
        if None in (x, y, nx, ny):
            continue
        length = math.hypot(nx, ny)
        if length > 1e-9:
            edges.append((x, y, nx / length, ny / length))
    return edges


def _visible_points(samples: list, cuts: list) -> list[tuple[float, float, float]]:
    """(x, y, pressure) in page space. A cut hides the side its normal points into."""
    pts = []
    for s in samples:
        if not isinstance(s, list) or len(s) < 2:
            continue
        x, y = _num(s[0]), _num(s[1])
        if x is None or y is None:
            continue
        p = _num(s[2]) if len(s) > 2 else None
        p = 1.0 if p is None else min(1.0, max(0.0, p))
        if any((x - cx) * nx + (y - cy) * ny > 0 for cx, cy, nx, ny in cuts):
            continue
        pts.append((x, y, p))
    return pts


def _src(el: dict) -> str:
    """Digest of what the file says about the stroke. Stored on the element, so a re-import can tell
    'the file changed' from 'he moved it on the canvas' without comparing live geometry."""
    body = json.dumps(
        [el[k] for k in GEOMETRY], sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(body.encode()).hexdigest()[:16]


class _Collector:
    def __init__(self) -> None:
        self.elements: list[dict] = []
        self.skipped: dict[str, int] = {}
        self.points_total = 0
        self.digests: dict[str, int] = {}

    def skip(self, why: str) -> None:
        self.skipped[why] = self.skipped.get(why, 0) + 1

    def add_stroke(self, item: dict, dy: float) -> None:
        samples = item.get("samples")
        if not isinstance(samples, list):
            return self.skip("stroke without samples")
        if len(samples) > MAX_POINTS_PER_STROKE:
            return self.skip(f"stroke over {MAX_POINTS_PER_STROKE} points")
        if len(self.elements) >= MAX_STROKES:
            raise ReadError(f"more than {MAX_STROKES} strokes")
        self.points_total += len(samples)
        if self.points_total > MAX_POINTS_TOTAL:
            raise ReadError(f"more than {MAX_POINTS_TOTAL} sample points")
        pts = _visible_points(samples, _cut_edges(item.get("cuts")))
        if not pts:
            return self.skip("stroke with no visible samples")
        if any(abs(x) > MAX_COORD or abs(y) > MAX_COORD for x, y, _ in pts):
            return self.skip("stroke outside the sane coordinate range")
        config = item.get("config") if isinstance(item.get("config"), dict) else {}
        tool = item.get("tool") if isinstance(item.get("tool"), str) else ""
        colour, opacity = _colour(config.get("rgba"))
        width = min(100.0, max(0.1, _num(config.get("base_width"), 2.0) or 2.0))
        # The id hashes the stroke itself, not its page offset, so an untouched stroke keeps its
        # id when a page above it changes. Identical strokes get a numeric suffix in file order.
        digest = hashlib.sha256(
            json.dumps(
                [tool, config, samples], sort_keys=True, separators=(",", ":"), allow_nan=False
            ).encode()
        ).hexdigest()[:16]
        n = self.digests.get(digest, 0)
        self.digests[digest] = n + 1
        x0, y0 = pts[0][0], pts[0][1] + dy
        points = [[round(x - pts[0][0], 2), round(y + dy - y0, 2)] for x, y, _ in pts]
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        self.elements.append(
            {
                "id": "xn-" + digest + ("" if n == 0 else f"-{n}"),
                "type": "freedraw",
                "x": round(x0, 2),
                "y": round(y0, 2),
                "width": round(max(xs) - min(xs), 2),
                "height": round(max(ys) - min(ys), 2),
                "angle": 0,
                "strokeColor": colour,
                "backgroundColor": "transparent",
                "fillStyle": "solid",
                "strokeWidth": width,
                "strokeStyle": "solid",
                "roughness": 0,
                "opacity": opacity,
                "points": points,
                "pressures": [round(p, 3) for _, _, p in pts],
                "simulatePressure": False,
                "isDeleted": False,
                "groupIds": [],
                "locked": False,
                "customData": {"xnotes": {"tool": tool}},
            }
        )
        self.elements[-1]["customData"]["xnotes"]["src"] = _src(self.elements[-1])

    def collect(self, items: Any, dy: float, depth: int = 0) -> None:
        if not isinstance(items, list):
            return
        if depth > MAX_NESTING:
            raise ReadError("items nested too deeply")
        for item in items:
            if not isinstance(item, dict):
                self.skip("non-object item")
            elif item.get("kind") == "stroke":
                self.add_stroke(item, dy)
            else:
                self.skip(str(item.get("kind"))[:40])


def read_file(path: str) -> dict[str, Any]:
    """Return {"format", "elements", "skipped"} for the .xnote or .xcanvas file at path."""
    doc = _manifest(_manifest_bytes(path))
    fmt = doc.get("format")
    if fmt not in ("xnote", "xcanvas"):
        raise ReadError("not an xnotes file")
    col = _Collector()
    if fmt == "xnote":
        pages = doc.get("pages")
        if not isinstance(pages, list) or len(pages) > MAX_PAGES:
            raise ReadError("pages missing or too many")
        dy = 0.0
        for page in pages:
            if not isinstance(page, dict):
                col.skip("non-object page")
                continue
            height = _num(page.get("height"), 0.0) or 0.0
            if height > MAX_PAGE_PX:
                raise ReadError(f"page taller than {MAX_PAGE_PX} px")
            col.collect(page.get("items"), dy)
            dy += max(0.0, height) + PAGE_GAP
    else:
        col.collect(doc.get("items"), 0.0)
    return {"format": fmt, "elements": col.elements, "skipped": col.skipped}

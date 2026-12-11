"""Mirror a folder of xnotes files into canvases, one canvas per file (INK-182, option B).

Off unless INKBRIDGE_XNOTES_DIR names a folder. Only top-level .xnote and .xcanvas regular files are
read. Nothing in the folder is ever written, renamed or deleted. The canvas is written through the
server's own paths (outline.create_document, db.merge_elements), so chunks, crops and recognition follow
as for any canvas. Re-imports tombstone strokes that left the file (ids starting "xn-" only), so
ink the user or an agent added on the canvas is never removed.
"""

import json
import logging
import os
import threading
import time
from pathlib import Path
from typing import Any

from inkbridge import config, db
from inkbridge.db import outline
from inkbridge.xnotes import reader

log = logging.getLogger("inkbridge.xnotes")

SUFFIXES = {".xnote", ".xcanvas"}
SETTLE_S = 2.0  # a file changed this recently may still be mid-write (the sync window is 2 s)
POLL_S = 5.0
ID_PREFIX = "xn-"
TITLE_MAX = 200
STATE_NAME = "xnotes-mirror.json"


def _inside(child: Path, parent: Path) -> bool:
    c, p = child.resolve(), parent.resolve()
    return c == p or p in c.parents


def _candidates(folder: Path):
    """Top-level regular .xnote and .xcanvas files; symlinks and Syncthing temp files are skipped."""
    for entry in sorted(folder.iterdir()):
        if entry.name.startswith((".syncthing.", "~syncthing~")):
            continue
        if entry.suffix not in SUFFIXES or entry.is_symlink() or not entry.is_file():
            continue
        yield entry


def _title(path: Path) -> str:
    clean = "".join(c for c in path.stem if c.isprintable()).strip()
    return clean[:TITLE_MAX] or "xnotes"


def _load_state(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _save_state(path: Path, state: dict[str, dict[str, Any]]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)  # a crash leaves the old state, never half a file


def _src(e: dict) -> str | None:
    return ((e.get("customData") or {}).get("xnotes") or {}).get("src")


def _scene_plan(stored: list[dict], parsed: list[dict]) -> list[dict]:
    """The batch for merge_elements: new or changed strokes, and tombstones for xn- strokes gone.

    Versions: a new id gets 1; an id that was tombstoned gets its version plus one, so it wins
    again; a live xn- id whose source in the file changed (a cut or a page resize) gets a new
    version. A live id whose source is unchanged is left alone, even if he moved it on the canvas.
    """
    by_id = {e["id"]: e for e in stored if isinstance(e.get("id"), str)}
    batch = []
    wanted = set()
    for e in parsed:
        wanted.add(e["id"])
        cur = by_id.get(e["id"])
        if cur is None:
            version = 1
        elif cur.get("isDeleted"):
            version = int(cur.get("version") or 0) + 1
        elif _src(cur) == _src(e):
            continue  # live, and the file has not changed this stroke: his canvas edits stand
        else:
            version = int(cur.get("version") or 0) + 1
        batch.append({**e, "version": version, "versionNonce": 1})
    for sid, cur in by_id.items():
        if sid.startswith(ID_PREFIX) and not cur.get("isDeleted") and sid not in wanted:
            batch.append({**cur, "isDeleted": True, "version": int(cur.get("version") or 0) + 1})
    return batch


def _write_canvas(conn, path: Path, doc_id: str | None, parsed: list[dict]) -> str:
    """Create the canvas (doc_id None) or update it in place. Returns its document id.

    The batch is checked before anything is created, so a page that cannot be merged leaves no
    empty canvas behind.
    """
    from inkbridge.api import MAX_ELEMENTS, _check_elements  # lazy: api imports this module

    stored: list[dict] = []
    if doc_id is not None:
        _, raw = db.get_scene(conn, doc_id, stubs=True)  # DocumentNotFound is handled by the caller
        stored = json.loads(raw)
    batch = _check_elements(_scene_plan(stored, parsed))
    if doc_id is None:
        doc_id = outline.create_document(conn, _title(path))["id"]  # TooManyDocuments at the cap
    if batch:
        db.merge_elements(conn, doc_id, batch, strict=True, max_elements=MAX_ELEMENTS)
    return doc_id


def sync_folder(folder: Path, *, now: float | None = None) -> dict[str, int]:
    """One pass over the folder. Returns counts: created, updated, unchanged, settling, failed."""
    if not folder.is_dir():
        raise ValueError("xnotes folder is not a directory")
    if _inside(config.db_path(), folder):
        raise ValueError("the Inkbridge data directory is inside the xnotes folder; refusing")
    now = time.time() if now is None else now
    state_file = config.db_path().parent / STATE_NAME
    state = _load_state(state_file)
    counts = {"created": 0, "updated": 0, "unchanged": 0, "settling": 0, "failed": 0, "gone": 0}
    conn = db.connect()
    try:
        for path in _candidates(folder):
            st = path.stat()
            key = {"size": st.st_size, "mtime_ns": st.st_mtime_ns}
            entry = state.get(path.name)
            if entry is not None and {k: entry.get(k) for k in key} == key:
                counts["unchanged"] += 1  # includes failed and gone files: no re-parse
                continue
            if now - st.st_mtime < SETTLE_S:
                counts["settling"] += 1
                continue
            doc_id = entry.get("document_id") if entry else None
            try:
                parsed = reader.read_file(str(path))["elements"]
                new_id = _write_canvas(conn, path, doc_id, parsed)
            except db.DocumentNotFound:  # deleted in the app: leave it gone, do not recreate it
                state[path.name] = {**key, "document_id": doc_id, "gone": True}
                counts["gone"] += 1
            except Exception as e:  # noqa: BLE001 - one bad file must not stop the files after it
                # Keep the canvas link: a later good save updates this canvas, not a new one.
                # The failure is recorded, so the file is not parsed again until it changes.
                log.warning("xnotes: skipped %s: %s", path.name, e)
                state[path.name] = {**key, "document_id": doc_id, "error": str(e)[:200]}
                counts["failed"] += 1
            else:
                state[path.name] = {**key, "document_id": new_id}
                counts["created" if doc_id is None else "updated"] += 1
            _save_state(state_file, state)
    finally:
        conn.close()
    return counts


def poll_forever(folder: Path, stop: threading.Event, interval_s: float = POLL_S) -> None:
    """Run sync_folder every interval until stop is set. A failed pass is logged, not fatal."""
    while not stop.is_set():
        try:
            counts = sync_folder(folder)
            if counts["created"] or counts["updated"] or counts["failed"]:
                log.info("xnotes sync: %s", counts)
        except Exception:
            log.exception("xnotes sync pass failed")
        stop.wait(interval_s)

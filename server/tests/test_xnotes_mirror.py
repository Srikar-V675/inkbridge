"""The xnotes folder mirror: creates, updates, tombstones, and never writes to the folder (INK-182)."""

import hashlib
import json
import os
import stat
import time
import zipfile

import pytest

from inkbridge import db
from inkbridge.xnotes import mirror

OLD = 1_000_000_000.0  # a file mtime far enough in the past to have settled
NOW = OLD + 3600


def stroke(x, tool="pen"):
    return {
        "kind": "stroke",
        "tool": tool,
        "config": {"rgba": [10, 20, 30, 255], "base_width": 2.0},
        "samples": [[x, 5, 0.5], [x + 10, 9, 0.6]],
    }


def write_xcanvas(path, items, mtime=OLD):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "manifest.json", json.dumps({"format": "xcanvas", "version": 1, "items": items})
        )
    os.utime(path, (mtime, mtime))
    return path


@pytest.fixture
def env(tmp_path, monkeypatch):
    """A temporary database and a folder outside the data directory."""
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("INKBRIDGE_DB", str(data / "inkbridge.db"))
    db.init_db(data / "inkbridge.db")
    folder = tmp_path / "xnotes"
    folder.mkdir()
    return folder


def live(doc_id):
    conn = db.connect()
    try:
        _, raw = db.get_scene(conn, doc_id, stubs=True)
    finally:
        conn.close()
    return json.loads(raw)


def live_ids(doc_id):
    return sorted(e["id"] for e in live(doc_id) if not e.get("isDeleted"))


def canvases():
    conn = db.connect()
    try:
        rows = conn.execute(
            "SELECT id, title FROM documents WHERE id <> ?", (db.DEFAULT_DOCUMENT_ID,)
        )
        return {r["title"]: r["id"] for r in rows}
    finally:
        conn.close()


def test_creates_one_canvas_per_file_with_strokes(env):
    write_xcanvas(env / "Lecture.xcanvas", [stroke(1), stroke(50)])
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["created"] == 1
    doc = canvases()["Lecture"]
    ids = live_ids(doc)
    assert len(ids) == 2 and all(i.startswith("xn-") for i in ids)
    el = live(doc)[0]
    assert el["type"] == "freedraw"
    assert el["customData"]["xnotes"]["tool"] == "pen"
    assert "draft" not in el["customData"]


def test_second_pass_changes_nothing(env):
    write_xcanvas(env / "a.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    before = live(canvases()["a"])
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["unchanged"] == 1 and counts["created"] == counts["updated"] == 0
    assert live(canvases()["a"]) == before


def test_update_adds_new_strokes_and_removes_gone_ones(env):
    path = write_xcanvas(env / "n.xcanvas", [stroke(1), stroke(50)])
    mirror.sync_folder(env, now=NOW)
    doc = canvases()["n"]
    before = set(live_ids(doc))
    write_xcanvas(path, [stroke(1), stroke(90)], mtime=OLD + 10)  # the second stroke was erased
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["updated"] == 1
    ids = set(live_ids(doc))
    assert len(ids) == 2 and ids < before | ids and len(ids & before) == 1
    tomb = [e["id"] for e in live(doc) if e.get("isDeleted")]
    assert len(tomb) == 1 and tomb[0] in before - ids


def test_a_removed_stroke_can_come_back(env):
    path = write_xcanvas(env / "r.xcanvas", [stroke(1), stroke(50)])
    mirror.sync_folder(env, now=NOW)
    doc = canvases()["r"]
    full = set(live_ids(doc))
    write_xcanvas(path, [stroke(1)], mtime=OLD + 10)
    mirror.sync_folder(env, now=NOW)
    assert len(live_ids(doc)) == 1
    write_xcanvas(path, [stroke(1), stroke(50)], mtime=OLD + 20)
    mirror.sync_folder(env, now=NOW)
    assert set(live_ids(doc)) == full


def test_ink_the_user_added_on_the_canvas_is_never_removed(env):
    path = write_xcanvas(env / "u.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    doc = canvases()["u"]
    conn = db.connect()
    try:
        user = {
            "id": "user-ink-1",
            "type": "freedraw",
            "x": 0,
            "y": 0,
            "points": [[0, 0], [5, 5]],
            "pressures": [0.5, 0.5],
            "version": 1,
            "versionNonce": 7,
            "isDeleted": False,
        }
        db.merge_elements(conn, doc, [user], strict=True)
    finally:
        conn.close()
    write_xcanvas(path, [stroke(70)], mtime=OLD + 10)  # file replaced entirely
    mirror.sync_folder(env, now=NOW)
    ids = live_ids(doc)
    assert "user-ink-1" in ids
    assert len([i for i in ids if i.startswith("xn-")]) == 1


def test_settling_file_is_not_read_yet(env):
    write_xcanvas(env / "s.xcanvas", [stroke(1)], mtime=NOW - 0.5)
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["settling"] == 1 and counts["created"] == 0
    assert canvases() == {}
    counts = mirror.sync_folder(env, now=NOW + 10)
    assert counts["created"] == 1


def test_broken_file_creates_nothing_and_is_read_again_when_fixed(env):
    bad = env / "bad.xnote"
    bad.write_bytes(b"not a zip")
    os.utime(bad, (OLD, OLD))
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["failed"] == 1 and canvases() == {}
    assert mirror.sync_folder(env, now=NOW)["unchanged"] == 1  # not parsed again while unchanged
    write_xcanvas(env / "bad.xnote", [stroke(1)], mtime=OLD + 10)
    assert mirror.sync_folder(env, now=NOW)["created"] == 1


def test_a_canvas_deleted_in_the_app_is_not_recreated(env):
    path = write_xcanvas(env / "g.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    doc = canvases()["g"]
    conn = db.connect()
    try:
        conn.execute(
            "PRAGMA foreign_keys = OFF"
        )  # hard delete; child tables are not the point here
        conn.execute("DELETE FROM scene_elements WHERE document_id = ?", (doc,))
        conn.execute("DELETE FROM scenes WHERE document_id = ?", (doc,))
        conn.execute("DELETE FROM documents WHERE id = ?", (doc,))
        conn.commit()
    finally:
        conn.close()
    write_xcanvas(path, [stroke(2)], mtime=OLD + 10)
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["gone"] == 1
    assert canvases() == {}


def test_symlinks_temp_files_and_other_extensions_are_ignored(env, tmp_path):
    real = write_xcanvas(tmp_path / "elsewhere.xcanvas", [stroke(1)])
    os.symlink(real, env / "link.xcanvas")
    write_xcanvas(env / ".syncthing.t.xcanvas", [stroke(1)])
    write_xcanvas(env / "~syncthing~t.xcanvas", [stroke(1)])
    write_xcanvas(env / "notes.zip", [stroke(1)])
    counts = mirror.sync_folder(env, now=NOW)
    assert counts == {
        "created": 0,
        "updated": 0,
        "unchanged": 0,
        "settling": 0,
        "failed": 0,
        "gone": 0,
    }
    assert canvases() == {}


def test_read_only_folder_is_left_exactly_as_it_was(env):
    write_xcanvas(env / "a.xcanvas", [stroke(1), stroke(2)])

    def snapshot():
        out = {}
        for p in sorted(env.iterdir()):
            st = p.stat()
            out[p.name] = (st.st_size, st.st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
        return out

    before = snapshot()
    for p in env.iterdir():
        p.chmod(0o444)
    env.chmod(0o555)
    try:
        mirror.sync_folder(env, now=NOW)
        mirror.sync_folder(env, now=NOW)
    finally:
        env.chmod(0o755)
    assert snapshot() == before
    assert sorted(p.name for p in env.iterdir()) == ["a.xcanvas"]
    assert stat.S_IMODE(env.stat().st_mode) == 0o755


def test_data_directory_inside_the_folder_is_refused(env, monkeypatch):
    monkeypatch.setenv("INKBRIDGE_DB", str(env / "inkbridge.db"))
    with pytest.raises(ValueError, match="inside the xnotes folder"):
        mirror.sync_folder(env, now=NOW)


def test_missing_folder_is_an_error_not_a_silent_no_op(tmp_path):
    with pytest.raises(ValueError, match="not a directory"):
        mirror.sync_folder(tmp_path / "nope", now=NOW)


def test_poller_runs_while_the_api_is_up(env, monkeypatch):
    """The API lifespan starts the poller when INKBRIDGE_XNOTES_DIR is set."""
    from fastapi.testclient import TestClient

    from inkbridge.api import app

    write_xcanvas(env / "live.xcanvas", [stroke(1)])
    monkeypatch.setenv("INKBRIDGE_XNOTES_DIR", str(env))
    with TestClient(app):
        deadline = time.time() + 10
        while time.time() < deadline and "live" not in canvases():
            time.sleep(0.1)
    assert "live" in canvases()


def test_a_path_that_is_not_a_folder_does_not_start_the_poller(env, monkeypatch):
    """shortcut: a bad path is only warned about at start-up; fix the env var and restart."""
    from fastapi.testclient import TestClient

    from inkbridge.api import app

    started = []
    monkeypatch.setattr(mirror, "poll_forever", lambda *a: started.append(a))
    monkeypatch.setenv("INKBRIDGE_XNOTES_DIR", str(env / "missing"))
    with TestClient(app):
        pass
    assert started == []


def test_absurd_file_does_not_block_the_files_after_it_or_make_empty_canvases(env):
    bad = env / "a-bad.xnote"
    with zipfile.ZipFile(bad, "w") as zf:
        zf.writestr(
            "manifest.json",
            json.dumps(
                {
                    "format": "xnote",
                    "version": 1,
                    "pages": [
                        {"height": 1.7e308, "items": []},
                        {"height": 1.7e308, "items": [stroke(1)]},
                    ],
                }
            ),
        )
    os.utime(bad, (OLD, OLD))
    write_xcanvas(env / "b-good.xcanvas", [stroke(1)])
    for _ in range(3):
        mirror.sync_folder(env, now=NOW)
    assert list(canvases()) == ["b-good"]


def test_a_file_that_breaks_after_a_good_import_keeps_its_canvas(env):
    path = write_xcanvas(env / "c.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    (doc_id,) = canvases().values()
    path.write_bytes(b"truncated mid-save")
    os.utime(path, (OLD + 10, OLD + 10))
    assert mirror.sync_folder(env, now=NOW)["failed"] == 1
    write_xcanvas(path, [stroke(1), stroke(2)], mtime=OLD + 20)
    assert mirror.sync_folder(env, now=NOW)["updated"] == 1
    assert canvases() == {"c": doc_id}
    assert len(live_ids(doc_id)) == 2


def test_cut_added_later_hides_points_on_reimport(env):
    path = write_xcanvas(env / "k.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    (doc_id,) = canvases().values()
    cut_stroke = {**stroke(1), "cuts": [[10.5, 0, 1, 0]]}  # hides the x=11 sample
    write_xcanvas(path, [cut_stroke], mtime=OLD + 10)
    assert mirror.sync_folder(env, now=NOW)["updated"] == 1
    (el,) = [e for e in live(doc_id) if not e.get("isDeleted")]
    assert len(el["points"]) == 1


def test_page_growing_above_moves_strokes_on_reimport(env):
    path = env / "p.xnote"

    def write(height):
        with zipfile.ZipFile(path, "w") as zf:
            zf.writestr(
                "manifest.json",
                json.dumps(
                    {
                        "format": "xnote",
                        "version": 1,
                        "pages": [
                            {"height": height, "items": []},
                            {"height": 100, "items": [stroke(1)]},
                        ],
                    }
                ),
            )

    write(100)
    os.utime(path, (OLD, OLD))
    mirror.sync_folder(env, now=NOW)
    (doc_id,) = canvases().values()
    write(300)
    os.utime(path, (OLD + 10, OLD + 10))
    assert mirror.sync_folder(env, now=NOW)["updated"] == 1
    (el,) = [e for e in live(doc_id) if not e.get("isDeleted")]
    assert el["y"] == 5 + 300 + 40


def test_a_user_move_on_an_imported_stroke_survives_a_later_file_change(env):
    path = write_xcanvas(env / "m.xcanvas", [stroke(1)])
    mirror.sync_folder(env, now=NOW)
    (doc_id,) = canvases().values()
    (el,) = [e for e in live(doc_id) if not e.get("isDeleted")]
    conn = db.connect()
    try:  # the user drags the stroke on the canvas: a higher version than the import
        db.merge_elements(
            conn,
            doc_id,
            [{**el, "x": el["x"] + 500, "version": el["version"] + 1, "versionNonce": 2}],
        )
    finally:
        conn.close()
    write_xcanvas(path, [stroke(1), stroke(2)], mtime=OLD + 10)  # an unrelated change in the file
    mirror.sync_folder(env, now=NOW)
    (moved,) = [e for e in live(doc_id) if e["id"] == el["id"]]
    assert moved["x"] == el["x"] + 500
    assert len(live_ids(doc_id)) == 2


def test_a_failing_file_with_an_unexpected_error_does_not_stop_the_others(env, monkeypatch):
    write_xcanvas(env / "a.xcanvas", [stroke(1)])
    write_xcanvas(env / "b.xcanvas", [stroke(2)])

    real = mirror._write_canvas

    def boom(conn, path, doc_id, parsed):
        if path.name == "a.xcanvas":
            raise RuntimeError("merge exploded")
        return real(conn, path, doc_id, parsed)

    monkeypatch.setattr(mirror, "_write_canvas", boom)
    counts = mirror.sync_folder(env, now=NOW)
    assert counts["failed"] == 1 and counts["created"] == 1

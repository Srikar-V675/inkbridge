"""MCP write_text and create_canvas (INK-043)."""

import asyncio
import json

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from inkbridge.agent.placement import estimate_size, overlaps
from inkbridge.canvas.hashes import bbox_of
from inkbridge.mcp import server
from inkbridge.mcp.client import ApiClient
from tests.test_drafts import measure
from tests.test_ops_api import USER_A, USER_B, seed


@pytest.fixture
def mcp_client(client):
    server.set_client(ApiClient(client))
    yield client
    server.set_client(None)


def call(name, **args):
    return json.loads(asyncio.run(server.mcp.call_tool(name, args)).content[0].text)


def box_of(out, text):
    w, h = estimate_size("write_text", {"text": text, "font_size": out["font_size"]})
    return {**out["placement"], "width": w, "height": h}


def test_write_text_queues_a_draft_op(mcp_client):
    out = call("write_text", text="Learning rate")
    assert out["status"] == "pending" and out["placement"] == {"x": 0, "y": 0}
    op = mcp_client.get(f"/ops/{out['op_id']}").json()
    assert op["type"] == "write_text" and op["payload"]["text"] == "Learning rate"


def test_stacked_writes_never_overlap_ink_or_each_other(mcp_client):
    seed(mcp_client)
    chunk = mcp_client.get("/documents/default/regions", params={"chunks": True}).json()[0]["id"]
    ink = [bbox_of([e]) for e in (USER_A, USER_B)]
    placed = []
    for i in range(8):
        text = f"note {i}\nwith a second, longer line"
        args = {"text": text, **({"anchor": chunk} if i % 3 == 0 else {})}
        placed.append(box_of(call("write_text", **args), text))
    for i, box in enumerate(placed):
        assert not any(overlaps(box, o) for o in ink), box
        assert not any(overlaps(box, o) for o in placed[:i]), box


def test_create_canvas_then_write_into_it_from_the_origin_down(mcp_client):
    out = call("create_canvas", title="Backpropagation")
    doc = out["document_id"]
    assert out["url"].endswith(f"/?canvas={doc}")
    assert mcp_client.get(f"/documents/{doc}/scene").json() == {
        "seq": 0,
        "version": 0,
        "elements": [],
    }
    first = call("write_text", text="Chain rule", document_id=doc)
    second = call("write_text", text="Gradients flow backwards", document_id=doc)
    assert first["placement"] == {"x": 0, "y": 0}
    assert second["placement"]["x"] == 0 and second["placement"]["y"] > 0
    assert not overlaps(box_of(first, "Chain rule"), box_of(second, "Gradients flow backwards"))
    ops = mcp_client.get(f"/documents/{doc}/ops").json()["ops"]
    assert len(ops) == 2 and mcp_client.get("/documents/default/ops").json()["ops"] == []


def test_create_canvas_only_ever_adds(mcp_client):
    seed(mcp_client)
    before = mcp_client.get("/documents/default/scene").json()
    a = call("create_canvas", title="Same title")
    b = call("create_canvas", title="Same title")
    assert a["document_id"] != b["document_id"]
    assert mcp_client.get("/documents/default/scene").json() == before


def test_write_text_cannot_name_existing_ink(mcp_client):
    seed(mcp_client)
    with pytest.raises(ToolError, match="existing_element_id"):
        call("write_text", text="x", anchor="user-a")
    with pytest.raises(ToolError, match="existing_element_id"):
        call("write_text", text="user-b")
    assert mcp_client.get("/documents/default/ops").json()["ops"] == []


def test_write_text_errors_say_what_to_do(mcp_client):
    with pytest.raises(ToolError, match="Not found.*document_id"):
        call("write_text", text="x", document_id="nope")
    with pytest.raises(ToolError, match="not on this canvas; get chunk ids from read_canvas"):
        call("write_text", text="x", anchor="no-such-chunk")
    with pytest.raises(ToolError, match="title"):
        call("create_canvas", title="   ")


def test_tools_are_registered():
    names = {t.name for t in asyncio.run(server.mcp.list_tools())}
    assert {"write_text", "create_canvas", "list_canvases", "draw_diagram", "edit_diagram"} <= names


def test_list_canvases_shows_new_canvas_and_hides_archived(mcp_client):
    seed(mcp_client)
    new = call("create_canvas", title="Listed canvas")["document_id"]
    ids = {c["id"] for c in call("list_canvases")["canvases"]}
    assert {"default", new} <= ids
    mcp_client.patch(f"/documents/{new}", json={"archived": True})
    assert new not in {c["id"] for c in call("list_canvases")["canvases"]}
    listed = {c["id"]: c for c in call("list_canvases", archived="all")["canvases"]}
    assert listed[new]["archived"] is True and listed[new]["title"] == "Listed canvas"
    assert new in listed[new]["url"]


def test_open_drafts_per_canvas_are_capped(mcp_client, monkeypatch):
    from inkbridge.db import ops as ops_db

    monkeypatch.setattr(ops_db, "MAX_OPEN_OPS", 3)
    for i in range(3):
        call("write_text", text=f"t{i}")
    with pytest.raises(ToolError, match="already has 3 drafts waiting"):
        call("write_text", text="one too many")
    # Once a browser drew one (measured), there is room again.
    op = mcp_client.get("/documents/default/ops").json()["ops"][0]
    measure(mcp_client, op)
    call("write_text", text="fits now")


def test_canvases_are_capped(mcp_client, monkeypatch):
    from inkbridge.db import outline

    total = len(mcp_client.get("/documents").json())
    monkeypatch.setattr(outline, "MAX_DOCUMENTS", total + 1)
    call("create_canvas", title="last one")
    with pytest.raises(ToolError, match="already .* canvases; write into an existing one"):
        call("create_canvas", title="too many")


def test_size_hint_changes_the_stored_font_size(mcp_client):
    small = call("write_text", text="x", size="small")["font_size"]
    plain = call("write_text", text="x")["font_size"]
    large = call("write_text", text="x", size="large")
    assert small < plain < large["font_size"]
    op = mcp_client.get(f"/ops/{large['op_id']}").json()
    assert op["payload"]["font_size"] == large["font_size"]


def test_unknown_size_is_a_tool_error(mcp_client):
    with pytest.raises(ToolError):
        call("write_text", text="x", size="huge")


def test_anchor_used_and_replacement_note(mcp_client):
    from tests.test_ops_api import _anchor_region, _link

    seed(mcp_client)
    a, b = _anchor_region(["user-a"]), _anchor_region(["user-b"])
    same = call("write_text", text="x", anchor=b)
    assert same["anchor_used"] == b and "note" not in same
    _link(a, status="orphaned", successor_of=b)
    moved = call("write_text", text="x", anchor=a)
    assert moved["anchor_used"] == b
    assert moved["note"] == f"anchor {a} was replaced by {b}; use {b} from now on"
    assert "anchor_used" not in call("write_text", text="x")


def test_dead_anchor_is_a_tool_error_naming_read_canvas(mcp_client):
    from tests.test_ops_api import _anchor_region, _link

    seed(mcp_client)
    a = _anchor_region(["user-a"])
    _link(a, status="orphaned", successor_of=None)
    with pytest.raises(ToolError, match="no longer exists.*read_canvas"):
        call("write_text", text="x", anchor=a)


def test_write_text_question_id(mcp_client):
    q = mcp_client.post("/documents/default/questions", json={"text": "why?"}).json()["id"]
    out = call("write_text", text="x", question_id=q, relation="answer")
    op = mcp_client.get(f"/ops/{out['op_id']}").json()
    assert op["payload"]["question_id"] == q and op["payload"]["relation"] == "answer"

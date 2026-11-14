"""INK-033: canvases, chunk outline in reading order, deep links, overview and full-size crops."""

import io

import pytest
from PIL import Image, features

from inkbridge import config, imaging
from tests.test_chunk_persistence import Canvas, row
from tests.test_chunker import arrow, rect

CHUNKS = "/documents/default/chunks"


def png(w, h, colour=(0, 0, 255)):
    out = io.BytesIO()
    Image.new("RGB", (w, h), colour).save(out, "PNG")
    return out.getvalue()


def upload(client, chunk_id, data):
    r = client.put(f"/regions/{chunk_id}/image", files={"image": ("c.png", data, "image/png")})
    assert r.status_code == 200, r.text


def page(client):
    # Two rows of two chunks plus a title; reading order: title, a, b, c, d.
    return Canvas(
        client,
        row("t", 3, x=0, y=0)
        + row("b", 3, x=600, y=205)
        + row("a", 3, x=0, y=200)
        + row("d", 3, x=600, y=400)
        + row("c", 3, x=0, y=410),
    )


def outline(client, **params):
    r = client.get(CHUNKS, params=params)
    assert r.status_code == 200, r.text
    return r.json()


def test_chunks_come_in_reading_order_with_the_outline_fields(client):
    canvas = page(client)
    body = outline(client)
    assert body["document"] == "default" and body["version"] == canvas.version
    assert body["chunk_count"] == 5
    firsts = [c["element_ids"][0] for c in body["chunks"]]
    assert firsts == ["t0", "a0", "b0", "c0", "d0"]
    assert [c["order"] for c in body["chunks"]] == [1, 2, 3, 4, 5]
    c = body["chunks"][0]
    assert set(c) >= {
        "id", "order", "kind", "bounds", "text", "latex", "status", "links", "deep_link",
        "content_hash", "text_hash", "png_stale",
    }  # fmt: skip
    assert c["status"] == "active" and c["png_stale"] is True and c["text"] is None
    assert outline(client) == body  # stable across reads


def test_order_is_stable_across_saves_that_do_not_move_anything(client):
    canvas = page(client)
    before = [c["id"] for c in outline(client)["chunks"]]
    canvas.el("a1")["version"] = 9  # churn only
    canvas.put()
    assert [c["id"] for c in outline(client)["chunks"]] == before


def test_png_stale_filter_keeps_page_order_numbers(client):
    page(client)
    chunks = outline(client)["chunks"]
    upload(client, chunks[1]["id"], png(4, 4))
    stale = outline(client, png_stale=1)["chunks"]
    assert [c["order"] for c in stale] == [1, 3, 4, 5]
    fresh = outline(client, png_stale=0)["chunks"]
    assert [c["id"] for c in fresh] == [chunks[1]["id"]]


def test_orphaned_chunks_are_listed_on_request_without_an_order(client):
    canvas = Canvas(client, row("e", 3) + row("f", 3, y=500))
    gone = canvas.chunk_of("e0")
    for i in range(3):
        canvas.el(f"e{i}")["isDeleted"] = True
    canvas.put()
    assert [c["id"] for c in outline(client)["chunks"]] != [gone["id"]]
    (orphan,) = outline(client, status="orphaned")["chunks"]
    assert orphan["id"] == gone["id"] and orphan["order"] is None
    assert len(outline(client, status="all")["chunks"]) == 2
    assert client.get(CHUNKS, params={"status": "bogus"}).status_code == 422


def test_links_are_listed_on_the_chunk_they_leave(client):
    els = [
        rect("a", 0, 0, 100, 100),
        rect("b", 2000, 0, 100, 100),
        arrow("arr", 100, 50, 1900, start="a", end="b"),
    ]
    Canvas(client, els)
    a, b = outline(client)["chunks"]
    link = {"to": b["id"], "kind": "arrow", "label": None, "confidence": None}
    assert a["links"] == [link] and b["links"] == []


def test_overview_draws_the_arrows_between_chunks(client):
    # INK-212: connectors are in no chunk crop, so the overview draws them itself
    Canvas(client, [rect("a", 0, 0, 100, 100), rect("b", 2000, 0, 100, 100)])
    r = client.get("/documents/default/overview", params={"max_width": 600})
    assert imaging._LINK not in colours(r.content, max_width=600)
    Canvas(
        client,
        [
            rect("a", 0, 0, 100, 100),
            rect("b", 2000, 0, 100, 100),
            arrow("arr", 100, 50, 1900, start="a", end="b"),
        ],
    )
    r = client.get("/documents/default/overview", params={"max_width": 600})
    assert imaging._LINK in colours(r.content, max_width=600)


def test_deep_links_use_the_configured_base(client, monkeypatch):
    page(client)
    first = outline(client)["chunks"][0]
    assert config.DEFAULT_PUBLIC_URL == "http://localhost:8000"
    assert first["deep_link"] == f"http://localhost:8000/?canvas=default&chunk={first['id']}"
    monkeypatch.setenv("INKBRIDGE_PUBLIC_URL", "http://laptop.local:5173/")
    first = outline(client)["chunks"][0]
    assert first["deep_link"] == f"http://laptop.local:5173/?canvas=default&chunk={first['id']}"


def test_overview_respects_the_width_cap_and_draws_boxes_for_missing_crops(client):
    page(client)  # no crops uploaded yet: every chunk is a box
    r = client.get("/documents/default/overview", params={"max_width": 300})
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    assert BLUE not in colours(r.content, max_width=300)
    for c in outline(client)["chunks"]:
        upload(client, c["id"], png(40, 20))
    r = client.get("/documents/default/overview", params={"max_width": 300})
    assert BLUE in colours(r.content, max_width=300)  # the crops are pasted in


BLUE = (0, 0, 255)


def colours(data, max_width):
    with Image.open(io.BytesIO(data)) as img:
        assert img.width <= max_width
        return {c for _, c in img.convert("RGB").getcolors(1 << 22)}


def test_overview_is_never_scaled_up_and_handles_empty_and_broken_crops(client):
    r = client.get("/documents/default/overview")
    assert r.status_code == 200  # empty canvas: a small blank image
    canvas = Canvas(client, row("a", 3))
    (c,) = canvas.chunks()
    _crop_path(c["id"]).write_bytes(b"not a png")  # drawn as a box, not a 500
    r = client.get("/documents/default/overview", params={"max_width": 4000})
    with Image.open(io.BytesIO(r.content)) as img:
        assert img.width < 200  # 55 px of ink plus padding, at scale 1


def _crop_path(region_id):
    path = config.crops_dir() / f"{region_id}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def test_region_png_returns_the_stored_bytes_unchanged(client):
    canvas = Canvas(client, row("a", 3))
    (c,) = canvas.chunks()
    assert client.get(f"/regions/{c['id']}/png").status_code == 404  # no crop yet
    data = png(3000, 40)  # wider than the /image cap
    upload(client, c["id"], data)
    r = client.get(f"/regions/{c['id']}/png")
    assert r.status_code == 200 and r.content == data
    assert r.headers["content-type"] == "image/png"
    assert client.get("/regions/nope/png").status_code == 404


def test_documents_can_be_created_and_listed(client, monkeypatch):
    monkeypatch.setenv("INKBRIDGE_PUBLIC_URL", "http://laptop.local:5173")
    r = client.post("/documents", json={"title": "  Linear algebra  "})
    assert r.status_code == 201
    doc = r.json()
    assert doc["title"] == "Linear algebra" and len(doc["id"]) == 12 and doc["version"] == 0
    assert doc["url"] == f"http://laptop.local:5173/?canvas={doc['id']}"
    assert client.get(f"/documents/{doc['id']}/scene").json() == {
        "seq": 0,
        "version": 0,
        "elements": [],
    }
    assert outline_of(client, doc["id"])["chunks"] == []
    listed = client.get("/documents").json()
    assert {d["id"] for d in listed} == {"default", doc["id"]}
    for bad in ({"title": ""}, {"title": "   "}, {"title": "x" * 201}, {}):
        assert client.post("/documents", json=bad).status_code == 422


def outline_of(client, doc_id):
    return client.get(f"/documents/{doc_id}/chunks").json()


def test_unknown_document_is_404_with_a_next_step(client):
    for path in ("/documents/nope/chunks", "/documents/nope/overview"):
        r = client.get(path)
        assert r.status_code == 404
        assert "GET /documents" in r.json()["detail"]


def test_interim_regions_chunks_route_still_lists_chunks(client):
    canvas = page(client)
    r = client.get("/documents/default/regions", params={"chunks": True, "limit": 500})
    assert r.status_code == 200
    assert {c["id"] for c in r.json()} == {c["id"] for c in canvas.chunks()}
    assert len(r.json()) == 5


def test_empty_public_url_falls_back_to_the_default(client, monkeypatch):
    monkeypatch.setenv("INKBRIDGE_PUBLIC_URL", "")
    page(client)
    assert outline(client)["chunks"][0]["deep_link"].startswith("http://localhost:8000/?canvas=")


def _tile(i, x, y, w=100, h=100, stale=False):
    return {"id": f"c{i}", "bounds": {"x": x, "y": y, "width": w, "height": h}, "png_stale": stale}


def _img(data):
    with Image.open(io.BytesIO(data)) as img:
        return img.convert("RGB")


def test_overview_area_is_capped_for_a_tall_canvas():
    tiles = [_tile(i, 0, i * 5000) for i in range(40)]  # 100 px wide, 200,000 px tall
    img = _img(imaging.overview(tiles, lambda _: None, max_width=4096))
    assert img.width * img.height <= imaging.OVERVIEW_MAX_PIXELS


def test_overview_frames_stale_crops_and_flattens_transparency():
    clear = io.BytesIO()
    Image.new("RGBA", (50, 50), (0, 0, 0, 0)).save(clear, "PNG")
    tiles = [_tile(0, 0, 0, stale=True), _tile(1, 400, 0)]
    img = _img(imaging.overview(tiles, lambda _: clear.getvalue(), max_width=1024))
    colours_ = {c for _, c in img.getcolors(1 << 22)}
    assert imaging._STALE in colours_
    assert (0, 0, 0) not in colours_  # the transparent crop shows white, not black


def _spread_tiles():
    # 20 chunks over about 17000 x 11000 px, the shape of a canvas written while zoomed in.
    tiles = [_tile(i, (i % 5) * 4250, (i // 5) * 3000, w=250, h=250) for i in range(19)]
    return tiles + [_tile(19, 16750, 10750, w=250, h=250)]


def _band_scale(band):
    x0 = min(c["bounds"]["x"] for c in band) - imaging.OVERVIEW_PAD
    x1 = max(c["bounds"]["x"] + c["bounds"]["width"] for c in band) + imaging.OVERVIEW_PAD
    return x0, x1


def test_plan_bands_keeps_every_box_at_least_24px():
    tiles = _spread_tiles()
    bands = imaging.plan_bands(tiles, 1568)
    assert len(bands) > 1
    assert sum(map(len, bands)) == 20
    assert [c["id"] for band in bands for c in band] == [c["id"] for c in tiles]  # order kept
    for band in bands:
        img = _img(imaging.overview(band, lambda _: None, 1568))
        x0, x1 = _band_scale(band)
        scale = img.width / (x1 - x0)
        assert scale * 250 >= imaging.MIN_BOX_PX - 1  # one px of rounding allowed


def test_plan_bands_single_band_when_it_fits():
    tiles = [_tile(i, i * 300, 0) for i in range(3)]
    assert [len(b) for b in imaging.plan_bands(tiles, 1568)] == [3]


def test_plan_bands_always_makes_progress():
    # A chunk too wide to ever reach 24 px is shown alone, never upscaled, and never loops.
    bands = imaging.plan_bands([_tile(0, 0, 0, w=5000, h=30), _tile(1, 0, 100)], 1568)
    assert [[c["id"] for c in b] for b in bands] == [["c0"], ["c1"]]


def _rect(text, pos, font):
    x, y = pos
    left, top, right, bottom = font.getbbox(text)
    return (x + left, y + top, x + right, y + bottom)


def test_label_positions_do_not_overlap():
    font = imaging._font(1568)
    anchors = [("a", (10, 40)), ("b", (14, 40)), ("c", (18, 40))]  # three boxes side by side
    placed = imaging._place_labels(anchors, font)
    assert [t for t, _ in placed] == ["a", "b", "c"]
    rects = [_rect(t, p, font) for t, p in placed]
    for i, a in enumerate(rects):
        for b in rects[i + 1 :]:
            overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
            assert not overlap, (a, b)
    assert all(x >= 0 and y >= 0 for x, y in (p for _, p in placed))


def test_overview_label_uses_a_sized_font():
    if not features.check("freetype2"):
        pytest.skip("Pillow without FreeType keeps the tiny bitmap font")
    assert imaging._font(1568).size >= 20
    img = _img(imaging.overview(_spread_tiles()[:2], lambda _: None, 1568))
    assert img.width <= 1568


def _spread_canvas(client, n=20):
    # n far-apart rectangles: each is its own chunk, 250 px tall, in reading order.
    els = [rect(f"r{i}", (i % 5) * 4250, (i // 5) * 3000, w=250, h=250) for i in range(n)]
    return Canvas(client, els)


def test_overview_pages_through_a_spread_canvas(client):
    _spread_canvas(client)
    first = client.get("/documents/default/overview", params={"max_width": 1568})
    assert first.status_code == 200 and first.headers["content-type"] == "image/png"
    assert first.headers["X-Overview-Total"] == "20" and first.headers["X-Overview-From"] == "0"
    count = int(first.headers["X-Overview-Count"])
    assert 0 < count < 20
    assert first.headers["X-Overview-Next"] == str(count)
    colours(first.content, max_width=1568)  # decodes as an image no wider than asked
    shown, nxt = 0, 0
    while True:
        r = client.get("/documents/default/overview", params={"max_width": 1568, "offset": nxt})
        assert r.headers["X-Overview-From"] == str(nxt)
        n = int(r.headers["X-Overview-Count"])
        assert n > 0
        shown += n
        if "X-Overview-Next" not in r.headers:
            break
        nxt = int(r.headers["X-Overview-Next"])
    assert shown == 20 and nxt + n == 20


def test_overview_offset_past_end_is_a_blank_image(client):
    _spread_canvas(client)
    r = client.get("/documents/default/overview", params={"offset": 99})
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    assert r.headers["X-Overview-Count"] == "0" and "X-Overview-Next" not in r.headers


def test_small_canvas_overview_is_one_band_without_next(client):
    page(client)
    r = client.get("/documents/default/overview")
    assert r.headers["X-Overview-Count"] == "5" and r.headers["X-Overview-Total"] == "5"
    assert "X-Overview-Next" not in r.headers


def test_tiny_chunks_do_not_split_their_neighbours_into_bands():
    # A 10-unit dot after every 250-unit box is ignored for sizing: the page still groups.
    tiles = _spread_tiles()
    dotted = []
    for tl in tiles:
        b = tl["bounds"]
        dotted += [tl, _tile(100 + int(tl["id"][1:]), b["x"] + 300, b["y"] + 40, w=10, h=10)]
    baseline = imaging.plan_bands(tiles, 1568)
    bands = imaging.plan_bands(dotted, 1568)
    assert sum(map(len, bands)) == len(dotted)
    assert [c["id"] for band in bands for c in band] == [c["id"] for c in dotted]
    assert len(bands) <= len(baseline) + 1  # 8 without the dots; one band per chunk would be 40

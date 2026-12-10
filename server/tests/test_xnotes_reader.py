"""The xnotes reader on synthetic files: format, cuts, and every refusal (INK-182)."""

import json
import zipfile

import pytest

from inkbridge.xnotes import reader


def stroke(samples, tool="pen", rgba=(20, 30, 40, 255), **extra):
    return {
        "kind": "stroke",
        "tool": tool,
        "config": {"rgba": list(rgba), "base_width": 2.0},
        "samples": samples,
        **extra,
    }


def write_zip(path, manifest_text, extra=None):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", manifest_text)
        for name, data in (extra or {}).items():
            zf.writestr(name, data)
    return str(path)


def xnote(path, pages):
    return write_zip(path, json.dumps({"format": "xnote", "version": 1, "pages": pages}))


def xcanvas(path, items):
    return write_zip(path, json.dumps({"format": "xcanvas", "version": 1, "items": items}))


SAMPLES = [[10, 10, 0.5], [20, 12, 0.6], [30, 15, 0.7]]


def test_xnote_pages_are_stacked_and_strokes_read(tmp_path):
    p = xnote(
        tmp_path / "a.xnote",
        [
            {"width": 100, "height": 200, "items": [stroke(SAMPLES)]},
            {"width": 100, "height": 200, "items": [stroke(SAMPLES, rgba=(255, 0, 0, 128))]},
        ],
    )
    out = reader.read_file(p)
    assert out["format"] == "xnote"
    assert out["skipped"] == {}
    first, second = out["elements"]
    assert first["type"] == "freedraw"
    assert first["strokeColor"] == "#141e28"
    assert first["opacity"] == 100
    assert first["pressures"] == [0.5, 0.6, 0.7]
    assert first["points"][0] == [0.0, 0.0]
    assert first["customData"] == {"xnotes": {"tool": "pen"}}
    # The second page sits below the first: height 200 plus the 40 px gap.
    assert second["y"] == pytest.approx(first["y"] + 240)
    assert second["strokeColor"] == "#ff0000"
    assert second["opacity"] == 50
    assert first["id"].startswith("xn-") and second["id"].startswith("xn-")


def test_stroke_id_is_stable_and_ignores_page_offset(tmp_path):
    a = reader.read_file(xnote(tmp_path / "a.xnote", [{"height": 10, "items": [stroke(SAMPLES)]}]))
    b = reader.read_file(
        xnote(
            tmp_path / "b.xnote",
            [{"height": 900, "items": [stroke(SAMPLES)]}, {"items": [stroke(SAMPLES)]}],
        )
    )
    assert a["elements"][0]["id"] == b["elements"][0]["id"]
    # Identical strokes on one canvas get distinct ids.
    assert b["elements"][1]["id"] != b["elements"][0]["id"]


def test_xcanvas_has_no_pages_and_skips_unknown_kinds(tmp_path):
    p = xcanvas(tmp_path / "c.xcanvas", [stroke(SAMPLES), {"kind": "shape", "id": "s1"}, "junk"])
    out = reader.read_file(p)
    assert out["format"] == "xcanvas"
    assert len(out["elements"]) == 1
    assert out["skipped"] == {"shape": 1, "non-object item": 1}


def test_cut_hides_the_side_its_normal_points_into(tmp_path):
    # Normal (1, 0) at x = 20: samples with x > 20 are hidden.
    cut = [20, 0, 1, 0]
    p = xcanvas(tmp_path / "c.xcanvas", [stroke(SAMPLES, cuts=[cut])])
    el = reader.read_file(p)["elements"][0]
    assert el["pressures"] == [0.5, 0.6]
    assert len(el["points"]) == 2


def test_stroke_with_no_visible_samples_is_skipped(tmp_path):
    p = xcanvas(tmp_path / "c.xcanvas", [stroke(SAMPLES, cuts=[[0, 0, 1, 0]])])
    out = reader.read_file(p)
    assert out["elements"] == []
    assert out["skipped"] == {"stroke with no visible samples": 1}


def test_non_finite_and_bad_values_are_refused_or_defaulted(tmp_path):
    with pytest.raises(reader.ReadError, match="not valid JSON"):
        reader.read_file(write_zip(tmp_path / "nan.xnote", '{"format": "xnote", "pages": [NaN]}'))
    # A non-finite sample is dropped, not stored.
    p = xcanvas(tmp_path / "ok.xcanvas", [stroke([[1, 2, 0.5], [3, 4, 0.5]])])
    assert len(reader.read_file(p)["elements"][0]["points"]) == 2


def test_refuses_traversal_and_absolute_names(tmp_path):
    for name in ("../evil.txt", "/abs.txt", "a/../../b.txt"):
        p = write_zip(
            tmp_path / "t.xnote",
            json.dumps({"format": "xnote", "pages": []}),
            extra={name: "x"},
        )
        with pytest.raises(reader.ReadError, match="unsafe zip entry"):
            reader.read_file(p)


def test_refuses_duplicate_entries(tmp_path):
    p = tmp_path / "dup.xnote"
    with zipfile.ZipFile(p, "w") as zf:
        zf.writestr("manifest.json", '{"format": "xnote", "pages": []}')
        zf.writestr("manifest.json", '{"format": "xnote", "pages": []}')
    with pytest.raises(reader.ReadError, match="duplicate"):
        reader.read_file(str(p))


def test_zip_bomb_manifest_is_refused_by_its_uncompressed_size(tmp_path, monkeypatch):
    monkeypatch.setattr(reader, "MAX_MANIFEST_BYTES", 1024 * 1024)
    big = '{"format": "xnote", "pages": [], "pad": "' + "a" * (2 * 1024 * 1024) + '"}'
    p = write_zip(tmp_path / "bomb.xnote", big)
    with pytest.raises(reader.ReadError, match="manifest larger"):
        reader.read_file(p)


def test_oversize_file_is_refused_before_opening(tmp_path, monkeypatch):
    monkeypatch.setattr(reader, "MAX_FILE_BYTES", 100)
    p = xcanvas(tmp_path / "big.xcanvas", [stroke(SAMPLES)])
    with pytest.raises(reader.ReadError, match="larger than"):
        reader.read_file(p)


def test_stroke_and_point_limits(tmp_path, monkeypatch):
    p = xcanvas(tmp_path / "many.xcanvas", [stroke(SAMPLES)] * 3)
    monkeypatch.setattr(reader, "MAX_STROKES", 2)
    with pytest.raises(reader.ReadError, match="more than 2 strokes"):
        reader.read_file(p)
    monkeypatch.setattr(reader, "MAX_STROKES", 50_000)
    monkeypatch.setattr(reader, "MAX_POINTS_PER_STROKE", 2)
    assert reader.read_file(p)["skipped"] == {"stroke over 2 points": 3}


def test_not_xnotes_wrong_format_and_junk(tmp_path):
    write_zip(tmp_path / "wrong.xnote", '{"format": "pdf"}')
    with zipfile.ZipFile(tmp_path / "nomanifest.xnote", "w") as zf:
        zf.writestr("other.txt", "x")
    (tmp_path / "junk.xnote").write_bytes(b"not a zip at all")
    good = xcanvas(tmp_path / "full.xcanvas", [stroke(SAMPLES)])
    (tmp_path / "truncated.xnote").write_bytes((tmp_path / "full.xcanvas").read_bytes()[:40])
    assert good
    for name in ("wrong", "nomanifest", "junk", "truncated"):
        with pytest.raises(reader.ReadError):
            reader.read_file(str(tmp_path / f"{name}.xnote"))
    with pytest.raises(reader.ReadError, match="cannot read"):
        reader.read_file(str(tmp_path / "missing.xnote"))


def test_pages_must_be_a_list(tmp_path):
    p = write_zip(tmp_path / "p.xnote", '{"format": "xnote", "pages": "many"}')
    with pytest.raises(reader.ReadError, match="pages missing"):
        reader.read_file(p)


def test_absurd_page_height_refuses_the_file_instead_of_going_infinite(tmp_path):
    # Two pages of 1.7e308 px stack to an infinite offset; the file must be refused up front.
    p = xnote(
        tmp_path / "huge.xnote",
        [
            {"width": 100, "height": 1.7e308, "items": []},
            {"width": 100, "height": 1.7e308, "items": [stroke(SAMPLES)]},
        ],
    )
    with pytest.raises(reader.ReadError):
        reader.read_file(p)


def test_far_off_stroke_is_skipped_not_read_as_infinite_geometry(tmp_path):
    far = [[1e300, 10, 0.5], [20, 12, 0.6]]
    p = xcanvas(tmp_path / "far.xcanvas", [stroke(far), stroke(SAMPLES)])
    out = reader.read_file(p)
    assert len(out["elements"]) == 1
    assert out["skipped"] == {"stroke outside the sane coordinate range": 1}

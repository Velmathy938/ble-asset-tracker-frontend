"""Plotly trace/axis inspection for F02, F04, F05, F06, F10. Requires plotly."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from views.floor import build_floor_figure  # noqa: E402
from views.history import build_rssi_figure  # noqa: E402

BASE = {"floor_id": "floor-1", "coordinate_unit": "m", "geometry_source": "illustrative",
        "bounds": {"xmin": 0, "xmax": 10, "ymin": 0, "ymax": 8},
        "rooms": [{"room_id": "R1", "name": "Room 1", "polygon": [[0, 0], [5, 0], [5, 8], [0, 8]]},
                  {"room_id": "R2", "name": "Room 2", "polygon": [[5, 0], [10, 0], [10, 8], [5, 8]], "restricted": True}],
         "anchors": [{"anchor_id": "A1", "x": 1, "y": 1}]}


def A(aid, x, y, floor="floor-1", conf=None, kind="unavailable", seq=1):
    return {"asset_id": aid, "floor_id": floor, "x": x, "y": y, "room_id": "R1", "confidence": conf,
            "confidence_kind": kind, "model_mode": "mock", "observed_at": "2026-12-05T12:00:00Z",
            "sequence": seq, "source": "dataset_replay", "rssi": {"A1": -65, "A2": None}}


def traces(ff, name):
    return [t for t in ff.fig.data if t.name == name]


def test_marker_at_known_position_and_equal_axes():  # F02
    ff = build_floor_figure(BASE, [A("demo-01", 2.0, 3.0)])
    t = traces(ff, "Asset")[0]
    assert list(t.x) == [2.0] and list(t.y) == [3.0] and list(t.text) == ["demo-01"]
    assert ff.fig.layout.yaxis.scaleanchor == "x" and ff.fig.layout.yaxis.scaleratio == 1
    assert ff.fig.layout.xaxis.title.text == "X (m)" and ff.fig.layout.yaxis.title.text == "Y (m)"
    assert ff.fig.layout.uirevision


def test_no_polygons_gives_scatter_fallback_then_illustrative_label():  # F04
    bare = dict(BASE, rooms=[])
    ff = build_floor_figure(bare, [A("a", 1, 1)])
    assert ff.geometry_kind == "scatter" and "no room polygons" in ff.geometry_note
    assert not [t for t in ff.fig.data if t.fill == "toself"]
    ff2 = build_floor_figure(BASE, [A("a", 1, 1)])
    assert ff2.geometry_kind == "illustrative" and "ILLUSTRATIVE" in ff2.geometry_note
    assert len([t for t in ff2.fig.data if t.fill == "toself"]) == 2
    ff3 = build_floor_figure(dict(BASE, geometry_source="dataset"), [A("a", 1, 1)])
    assert ff3.geometry_kind == "verified"


def test_polygons_closed_and_restricted_legend():
    ff = build_floor_figure(BASE, [])
    for t in [t for t in ff.fig.data if t.fill == "toself"]:
        assert (t.x[0], t.y[0]) == (t.x[-1], t.y[-1])
    assert traces(ff, "Restricted room")


def test_null_omitted_and_oob_flagged_not_clipped():  # F05
    ff = build_floor_figure(BASE, [A("ok", 2, 3), A("null", None, 3), A("oob", 14.0, 3.0)])
    assert ff.null_coord_ids == ["null"] and ff.out_of_bounds_ids == ["oob"]
    oob = traces(ff, "Asset (out of bounds)")[0]
    assert list(oob.x) == [14.0]  # true position kept
    assert ff.fig.layout.xaxis.range[1] >= 14.0  # axes expand rather than clip
    assert "null" not in [s for t in ff.fig.data if t.mode and "text" in t.mode and t.text is not None for s in t.text]


def test_selected_asset_distinct_and_hover_details():  # F06
    a = A("sel", 2, 3, conf=0.62, kind="uncalibrated_score")
    ff = build_floor_figure(BASE, [a, A("other", 6, 3)], selected_id="sel")
    sel = traces(ff, "Selected asset")[0]
    assert sel.marker.symbol == "diamond"
    assert "0.62 (uncalibrated score)" in sel.hovertext[0] and "Room 1" in sel.hovertext[0]
    assert "radius" not in " ".join(t.name or "" for t in ff.fig.data).lower()
    assert not ff.fig.layout.shapes  # no confidence circle drawn
    plain = build_floor_figure(BASE, [A("n", 1, 1)])
    assert "Confidence: —" in traces(plain, "Asset")[0].hovertext[0]


def test_history_path_never_joins_floors_or_nulls():  # F10
    items = [A("h", 1, 1, seq=1), A("h", 2, 2, seq=2), A("h", 7, 7, floor="floor-2", seq=3),
             A("h", 3, 3, seq=4), A("h", None, None, seq=5), A("h", 4, 4, seq=6)]
    ff = build_floor_figure(BASE, [], path_items=items)
    path = traces(ff, "History path (oldest to newest)")[0]
    xs = list(path.x)
    assert 7 not in xs and None in xs and ff.path_other_floor == 1 and ff.path_points == 4
    assert xs == [1, 2, None, 3, None, 4]  # gap at floor change and at null coordinates


def test_other_floor_assets_not_overlaid():
    ff = build_floor_figure(BASE, [A("f2", 1, 1, floor="floor-2")])
    assert ff.other_floor_ids == ["f2"] and not ff.plotted


def test_rssi_gaps_preserved():
    items = [A("h", 1, 1, seq=1), A("h", 1, 1, seq=2)]
    items[1]["rssi"] = {"A1": None, "A2": -70}
    fig = build_rssi_figure(items)
    a1 = [t for t in fig.data if t.name == "A1"][0]
    assert list(a1.y) == [-65, None] and a1.connectgaps is False

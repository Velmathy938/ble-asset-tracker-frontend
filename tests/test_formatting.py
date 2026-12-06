import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from formatting import (DASH, asset_rows, fmt_age, fmt_confidence, mean_confidence, room_label,  # noqa: E402
                        sort_assets_recent_first, split_assets)

FLOOR = {"floor_id": "floor-1", "bounds": {"xmin": 0, "xmax": 10, "ymin": 0, "ymax": 8},
         "rooms": [{"room_id": "R1", "name": "Room 1", "polygon": []}]}


def A(aid, x=1.0, y=1.0, floor="floor-1", conf=None, kind="unavailable", mode="mock", t="2026-12-05T12:00:00Z", seq=1):
    return {"asset_id": aid, "floor_id": floor, "x": x, "y": y, "room_id": "R1", "confidence": conf,
            "confidence_kind": kind, "model_mode": mode, "observed_at": t, "sequence": seq, "source": "dataset_replay"}


def test_null_oob_and_other_floor_split():  # F05 / F10
    s = split_assets([A("ok"), A("null", x=None), A("oob", x=12.0), A("f2", floor="floor-2")], FLOOR)
    assert [a["asset_id"] for a in s.plotted] == ["ok", "oob"]
    assert [a["asset_id"] for a in s.null_coords] == ["null"]
    assert [a["asset_id"] for a in s.out_of_bounds] == ["oob"]
    assert [a["asset_id"] for a in s.other_floor] == ["f2"]


def test_confidence_dash_and_labels():  # F06
    assert fmt_confidence(A("a")) == DASH
    assert fmt_confidence(A("a", conf=0.62, kind="uncalibrated_score")) == "0.62 (uncalibrated score)"
    assert fmt_confidence(A("a", conf=0.5, kind="unavailable")) == DASH  # never trust a value labelled unavailable


def test_mean_confidence_only_when_comparable():
    same = [A("a", conf=0.4, kind="uncalibrated_score"), A("b", conf=0.6, kind="uncalibrated_score")]
    m = mean_confidence(same)
    assert abs(m.value - 0.5) < 1e-9 and m.kind == "uncalibrated_score"
    mixed = same + [A("c", conf=0.9, kind="calibrated_probability")]
    assert mean_confidence(mixed).value is None
    assert mean_confidence([A("a", conf=0.4, kind="uncalibrated_score", mode="mock"),
                            A("b", conf=0.6, kind="uncalibrated_score", mode="trained")]).value is None
    assert mean_confidence([A("a")]).value is None


def test_age_and_room_label():
    now = datetime(2026, 12, 5, 12, 0, 30, tzinfo=timezone.utc)
    assert fmt_age("2026-12-05T12:00:00Z", now) == "30 s ago"
    assert fmt_age(None, now) == DASH
    assert room_label(FLOOR, "R1") == "Room 1" and room_label(FLOOR, "R9") == "R9" and room_label(FLOOR, None) == DASH


def test_rows_sorted_recent_first_with_dashes():
    now = datetime(2026, 12, 5, 12, 1, tzinfo=timezone.utc)
    rows = asset_rows([A("old", t="2026-12-05T12:00:00Z"), A("new", x=None, t="2026-12-05T12:00:50Z")], FLOOR, now)
    assert [r["ID"] for r in rows] == ["new", "old"]
    assert rows[0]["X (m)"] == DASH

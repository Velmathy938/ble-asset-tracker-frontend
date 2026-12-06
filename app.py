"""BLE asset tracker dashboard. Run from this directory: python -m streamlit run app.py"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

from api_client import ApiResult, make_client  # noqa: E402
from config import ConfigError, load_config  # noqa: E402
from formatting import DASH, CONFIDENCE_KIND_LABELS, mean_confidence  # noqa: E402
from views.alerts import render_alerts  # noqa: E402
from views.assets import render_assets  # noqa: E402
from views.floor import render_floor  # noqa: E402
from views.history import render_history  # noqa: E402

st.set_page_config(page_title="BLE Asset Tracker", layout="wide")


@dataclass
class Snap:
    data: Any
    stale: bool
    error: Optional[ApiResult]
    at: Optional[datetime]


def fetch(key: str, result: ApiResult) -> Snap:
    """Keep the last good snapshot; on failure return it flagged stale together with the error."""
    snaps = st.session_state.setdefault("snaps", {})
    if result.ok:
        snaps[key] = {"data": result.data, "at": datetime.now(timezone.utc)}
        return Snap(result.data, False, None, snaps[key]["at"])
    prev = snaps.get(key)
    return Snap(prev["data"] if prev else None, prev is not None, result, prev["at"] if prev else None)


def cached(key: str) -> Any:
    return (st.session_state.get("snaps", {}).get(key) or {}).get("data")


def asset_ids(assets_data: Any) -> List[str]:
    return [a["asset_id"] for a in (assets_data or {}).get("items", [])]


def effective_selection(ids: List[str]) -> Optional[str]:
    sel = st.session_state.get("sel")
    if sel in ids:
        return sel
    return ids[0] if ids else sel  # keep remembered selection while data is temporarily missing


def run_action(name: str, client) -> None:
    fn = {"start": client.replay_start, "stop": client.replay_stop, "reset": client.replay_reset}[name]
    res = fn()
    if res.ok:
        st.session_state["flash"] = ("success", f"Replay {name}: status is now '{res.data['replay_status']}'.")
        if name == "reset":
            st.session_state.get("snaps", {}).clear()
            st.session_state["confirm_reset"] = False
    else:
        st.session_state["flash"] = ("error", f"Replay {name} failed ({res.error_code}): {res.error_message}")


def sidebar(cfg, client) -> None:
    sb = st.sidebar
    sb.header("Controls")
    ids = asset_ids(cached("assets"))
    if ids:
        sel = effective_selection(ids)
        sb.selectbox("Asset", ids, index=ids.index(sel) if sel in ids else 0, key="_sel_widget",
                     on_change=lambda: st.session_state.__setitem__("sel", st.session_state["_sel_widget"]))
    else:
        sb.caption("Asset selector: no assets known yet.")

    status = (cached("assets") or {}).get("replay_status")
    off = cfg.demo_fixtures
    sb.subheader("Replay")
    if off:
        sb.caption("Replay controls are disabled in fixture mode (no backend).")
    sb.button("Start / resume", disabled=off or status == "running", on_click=run_action, args=("start", client),
              use_container_width=True)
    sb.button("Pause", disabled=off or status not in (None, "running"), on_click=run_action,
              args=("stop", client), use_container_width=True)
    sb.checkbox("Confirm reset (clears histories and alerts)", key="confirm_reset", disabled=off)
    sb.button("Reset", disabled=off or not st.session_state.get("confirm_reset", False),
              on_click=run_action, args=("reset", client), use_container_width=True)
    flash = st.session_state.pop("flash", None)
    if flash:
        (sb.success if flash[0] == "success" else sb.error)(flash[1])

    sb.subheader("Refresh")
    sb.toggle("Auto-refresh", value=True, key="auto_refresh")
    sb.slider("Refresh interval (s)", 1.0, 30.0, float(max(1.0, min(30.0, cfg.poll_seconds))), 0.5,
              key="interval")
    sb.button("Refresh now", use_container_width=True)
    sb.caption(f"Mode: {'fixtures (MOCK DATA)' if off else 'backend'}  \nAPI: {cfg.api_base_url if not off else 'not used'}")


def show_errors(snaps: dict) -> None:
    for label, s in snaps.items():
        if s is None or s.error is None:
            continue
        msg = f"{label}: {s.error.error_code}: {s.error.error_message}"
        if s.stale and s.at:
            st.error(f"{msg}. Showing the last successful snapshot from {s.at:%H:%M:%S} UTC (STALE).")
        else:
            st.error(f"{msg}. No earlier snapshot is available.")


def dashboard(client, cfg) -> None:
    health = fetch("health", client.health())
    floor = fetch("floor", client.floor())
    assets = fetch("assets", client.assets())
    alerts = fetch("alerts", client.alerts(50))
    ids = asset_ids(assets.data)
    sel = effective_selection(ids)
    history = fetch(f"history:{sel}", client.history(sel, 100)) if sel else None
    now = datetime.now(timezone.utc)

    items = (assets.data or {}).get("items", [])
    status = (assets.data or {}).get("replay_status")
    alert_items = (alerts.data or {}).get("items", [])
    modes = sorted({a["model_mode"] for a in items})

    # status bar
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown("**Replay of recorded RSSI**  \nnot live hardware")
    if health.error and not health.stale:
        c2.markdown("**Backend**  \nunreachable / error")
    elif health.error:
        c2.markdown("**Backend**  \nerror (stale data)")
    else:
        c2.markdown(f"**Backend**  \n{health.data['status']}" + (" (fixtures)" if client.is_fixture else ""))
    c3.markdown("**Model mode**  \n" + (", ".join(modes) if modes else DASH))
    c4.markdown(f"**Last refresh**  \n{now:%H:%M:%S} UTC")

    show_errors({"Health": health, "Floor": floor, "Assets": assets, "Alerts": alerts, "History": history})

    if "mock" in modes:
        st.warning("MOCK MODEL: positions come from a mock model and are illustrative only. "
                   "They are not ML inference and no accuracy is implied.")
    if "trained" in modes:
        st.info("Trained-model output shown from a replay of recorded RSSI. "
                "This dashboard makes no accuracy or latency claims.")

    # KPIs
    mc = mean_confidence(items)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Assets observed", len(items) if assets.data is not None else DASH)
    k2.metric("Alerts (recent, max 50)", len(alert_items) if alerts.data is not None else DASH)
    k3.metric("Mean confidence" + (f" ({CONFIDENCE_KIND_LABELS[mc.kind]})" if mc.kind else ""),
              f"{mc.value:.2f}" if mc.value is not None else DASH, help=mc.note)
    k4.metric("Replay status", status or DASH)
    if status in ("completed", "paused"):
        st.caption(f"Replay is {status}; markers will not change until it is started.")

    st.subheader("Floor view")
    if floor.data:
        render_floor(st, floor.data, items, sel)
    else:
        st.info("Floor metadata is unavailable, so the map cannot be drawn.")

    st.subheader("Assets")
    render_assets(st, floor.data, items, now)

    st.subheader(f"History: {sel}" if sel else "History")
    render_history(st, floor.data, sel, (history.data or {}).get("items") if history else None)

    st.subheader("Alerts (newest first)")
    render_alerts(st, alert_items)


def main() -> None:
    st.title("BLE Asset Tracker: Frontend PoC")
    try:
        cfg = load_config()
    except ConfigError as exc:
        st.error(f"Configuration error: {exc}")
        st.stop()
    if cfg.demo_fixtures:
        st.warning("MOCK DATA: fixtures mode. Nothing on this page comes from a backend or from real BLE hardware.")

    key = (cfg.demo_fixtures, cfg.api_base_url)
    if st.session_state.get("_client_key") != key:
        st.session_state["_client"], st.session_state["_client_key"] = make_client(cfg), key
    client = st.session_state["_client"]

    # prime the cache so the sidebar selector and status-aware buttons have data on a full rerun
    fetch("assets", client.assets())
    sidebar(cfg, client)

    every = float(st.session_state.get("interval", cfg.poll_seconds)) if st.session_state.get("auto_refresh", True) else None
    st.fragment(run_every=every)(dashboard)(client, cfg)


main()

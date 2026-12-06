from __future__ import annotations

from typing import Any, Dict, List

from formatting import fmt_ts, sort_assets_recent_first

WARNING_TYPES = {"zone_violation"}


def render_alerts(st, items: List[Dict[str, Any]]) -> None:
    if not items:
        st.info("No alerts reported by the backend.")
        return
    box = st.container(height=300)
    for al in sort_assets_recent_first(items):  # newest first (same time/sequence ordering)
        text = f"{fmt_ts(al.get('observed_at'))} · {al.get('asset_id')} · {al.get('message')}"
        if al.get("type") in WARNING_TYPES:
            box.warning("Zone violation: " + text)
        else:
            box.info(f"{al.get('type', 'alert')}: " + text)

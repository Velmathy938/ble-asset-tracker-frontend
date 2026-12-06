from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from formatting import asset_rows


def render_assets(st, floor: Optional[Dict[str, Any]], items: List[Dict[str, Any]], now: datetime) -> None:
    if not items:
        st.info("No assets reported yet. Start the replay from the sidebar, or check the backend status above.")
        return
    st.dataframe(asset_rows(items, floor, now), hide_index=True, use_container_width=True)
    st.caption("“Last seen” is the age of the replay processing time (observed_at), i.e. replay freshness, "
               "not proof that a physical tag is online.")

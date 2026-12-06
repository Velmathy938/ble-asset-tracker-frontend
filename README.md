# BLE Asset Tracker: Frontend (Streamlit + Plotly)

Dashboard for the 6G-ready BLE asset tracker PoC. It **replays recorded RSSI**; it is not live hardware and makes no accuracy, latency or confidence claims. Mock model output is always labelled as mock.

## Setup (Windows PowerShell, Python 3.11)
```powershell
cd frontend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

## Run
```powershell
# Fixture mode (no backend): persistent MOCK DATA banner
$env:DEMO_FIXTURES="true"; python -m streamlit run app.py

# Real mode (backend on port 8000, frontend on 8501)
$env:DEMO_FIXTURES="false"; $env:API_BASE_URL="http://127.0.0.1:8000"; python -m streamlit run app.py --server.address 127.0.0.1
```

## Environment variables
| Variable | Default | Meaning |
|---|---|---|
| `API_BASE_URL` | `http://127.0.0.1:8000` | Backend base URL |
| `DEMO_FIXTURES` | `false` | `true` reads `fixtures/*.json`. Never a silent fallback on network failure |
| `POLL_SECONDS` | `2` | Initial refresh interval (0.5 to 60); adjustable in the sidebar |

## Tests
```powershell
python -m pytest -q
```
Files: `test_api_client.py` (HTTP boundary, config, fixtures), `test_formatting.py`, `test_floor.py` (Plotly traces/axes), `test_app.py` (Streamlit AppTest against a local stub server).

## Contract notes
- Endpoint strings exist only in `api_client.py`; responses are validated against contract v1 (enums, `[0,1]` confidence, no NaN, metres).
- `restricted: true` on a room is an **optional extension** (not in contract v1) used only for the restricted-room legend. Confirm with the lead.
- Floor geometry `illustrative` is flagged on the chart; a floor without polygons renders as a plain coordinate scatter.

## Known limitations
- The asset selector is in the sidebar, outside the auto-refresh fragment, so newly appearing assets show up in it after the next interaction or "Refresh now".
- Sidebar button enabled/disabled state is based on the latest replay status at the last full rerun; start/stop are idempotent so a stale state is harmless.
- Dependency pins were install-tested once on Windows with Python 3.11.9 (see `TEST_REPORT.md`).
- Evidence (screenshots and a fixture-mode demo video) is in `evidence/`. Everything involving a real backend is still NOT RUN (see `TEST_REPORT.md`).

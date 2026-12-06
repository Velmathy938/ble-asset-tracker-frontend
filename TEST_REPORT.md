# TEST_REPORT.md

- Date: 2026-12-06
- Code commit hash: `c858a9c` (this report was edited after that commit)
- Environment: Windows, PowerShell, Python 3.11.9, fresh virtual environment, streamlit 1.41.1, plotly 5.24.1, pytest 8.3.4 (installed from `requirements.txt`)

## Commands run
1. `py -3.11 -m venv .venv`, then `.\.venv\Scripts\Activate.ps1`
2. `python -m pip install -r requirements.txt` (result: Successfully installed)
3. `python -m pytest -q` (result: **36 passed in 33.47s**)
4. `$env:DEMO_FIXTURES="true"; python -m streamlit run app.py` (fixture mode, checked manually)
5. `$env:DEMO_FIXTURES="false"; python -m streamlit run app.py` with no backend running (checked manually)

## Acceptance tests
| ID | Expected | Actual | Status | Evidence |
|---|---|---|---|---|
| F01 | Clean install and start without traceback | Install and `python -m streamlit run app.py` worked on a fresh venv | PASS | evidence/F02_fixture_top.png |
| F02 | Marker/table at (2,3) R1, MOCK DATA label | Automated test passed; MOCK DATA banner, marker and table seen in the browser | PASS | evidence/F02_fixture_top.png, evidence/F02_fixture_bottom.png |
| F03 | Update within two polling cycles | Automated data-path test passed (table updates on new snapshot); timing against a real backend not measured | PARTIAL (timing NOT RUN) | tests/test_app.py |
| F04 | Scatter fallback; illustrative geometry labelled | Automated test passed; ILLUSTRATIVE label seen in the browser | PASS | evidence/F02_fixture_top.png |
| F05 | Null omitted and counted; out-of-bounds flagged | Automated tests passed; `demo-03` (no coordinates) is not drawn and the note says so | PASS | evidence/F02_fixture_top.png |
| F06 | Dash for null; score labelled; no invented radius | Automated tests passed; dash and "uncalibrated score" seen in the table | PASS | evidence/F02_fixture_bottom.png |
| F07 | Start, pause, resume, reset against real backend | Not run: no backend yet. Client POST routes and no-retry covered by automated tests | NOT RUN | n/a |
| F08 | Empty states, no exception | Automated tests passed | PASS | tests/test_app.py |
| F09 | Timeout, refusal, invalid JSON, 503; no silent fixture fallback; recovery | Automated tests passed (including stale snapshot and recovery); connection refused seen in the browser with no fixture data | PASS | evidence/F09_backend_down.png |
| F10 | Selection persists; history ordered; no cross-floor lines | Automated tests passed; selecting `demo-02` changed the history and path | PASS | evidence/F10_selection_history_top.png, evidence/F10_selection_history_bottom.png |
| F11 | Desktop and narrow viewport | Not run | NOT RUN | n/a |
| F12 | mock/trained distinguished; no accuracy claim | Automated tests with stub backend responses passed; mock warning seen in the browser. Not tested with a real trained model | PARTIAL (real trained model BLOCKED) | tests/test_app.py, evidence/F02_fixture_top.png |

## Final integration gate
BLOCKED: needs the backend and the lead's trained model. Not attempted.

## Demo recording
evidence/demo_fixture_mode.mp4: walkthrough of fixture mode only (not an end-to-end run with the backend).

## Known limitations
- No test against a real backend has been run (F07, F03 timing, integration gate).
- Narrow-viewport check (F11) not done.
- Asset selector in the sidebar updates after the next interaction or "Refresh now".
- Streamlit may show a "Connection error" or "Bad message format" popup in an old browser tab after the server restarts; opening a new tab removes it.

# TEST_REPORT.md

- Date: 2026-12-06
- Commit hash: NOT AVAILABLE (code not yet committed to the team repo)
- Environment: authoring sandbox, Python 3.12.3, **no network, streamlit/plotly/pytest not installed**. This is not the target environment (Python 3.11, Windows).

## What was actually executed
Command: `python3 /tmp/shim/run.py tests/test_api_client.py tests/test_formatting.py`
(a minimal local stand-in for pytest, because pytest could not be installed).
Result: **20 passed, 0 failed, 20 total**. Real `python -m pytest -q` has NOT been run.

## Acceptance tests
| ID | Expected | Actual | Status | Evidence |
|---|---|---|---|---|
| F01 | Clean install and start without traceback | Not executed (no streamlit) | NOT RUN | n/a |
| F02 | Marker/table at (2,3) R1, MOCK DATA label | Fixture values verified in `test_fixtures_valid_and_controls_disabled`; plot and banner tests written | NOT RUN (plot/UI), PASS (fixture data only) | tests/test_api_client.py |
| F03 | Update within two polls | Data path test written; timing is manual | NOT RUN | n/a |
| F04 | Scatter fallback; illustrative label | Test written (`test_floor.py`) | NOT RUN | n/a |
| F05 | Null omitted/counted; out-of-bounds flagged | Split logic PASS (`test_null_oob_and_other_floor_split`); trace checks NOT RUN | PARTIAL | tests/test_formatting.py |
| F06 | Dash for null; score labelled; no radius | Formatting PASS; hover/trace checks NOT RUN | PARTIAL | tests/test_formatting.py |
| F07 | Start/pause/resume/reset against real backend | Client POST routes and no-retry PASS; UI flow needs backend | NOT RUN (UI), PASS (client) | tests/test_api_client.py |
| F08 | Empty states, no exception | Client empty-items PASS; AppTest NOT RUN | PARTIAL | tests/test_api_client.py |
| F09 | Timeout, refusal, bad JSON, 503; no fallback; recovery | Client PASS (all four plus recovery); AppTest NOT RUN | PARTIAL | tests/test_api_client.py |
| F10 | Selection persists; no cross-floor lines | Other-floor split PASS; path-gap test NOT RUN | PARTIAL | tests/test_formatting.py |
| F11 | Desktop and narrow viewport | Manual check not done | NOT RUN | n/a |
| F12 | mock/trained labelled, no accuracy claim | AppTest written, NOT RUN | NOT RUN | tests/test_app.py |

## Final integration gate
BLOCKED: needs the backend and the lead's trained model. Not attempted.

## Known limitations
See README. Screenshots and demo recording: NOT PRODUCED.

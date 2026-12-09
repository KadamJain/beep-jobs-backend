# Backend Notes (`job-feed-starter`)

- **What broke (root causes):** `normalize_city` didn't lowercase input before `CITY_ALIASES` lookup; `min_years` returned `nums[-1]` (highest) instead of `min(...)` so `"0-2 yrs"`/`"1-3 years"` were excluded; `dedupe` was case-sensitive and didn't normalize city aliases.
- **What changed (`jobfeed/feed.py`):** Lowercased key lookup in `normalize_city`, switched `min_years` to `min(int(n) for n in nums) if nums else None`, normalized `(company, title, normalize_city(city))` in `dedupe`, and added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest first.
- **New APIs (`app.py`):** Added FastAPI endpoints `GET /`, `GET /jobs` (city/role search), `POST /requests` (persists alerts to `requests.json` with thread lock and temp fallback), and `GET /requests` (newest first), with CORS enabled.
- **Thrown away / tests:** Kept `tests/test_feed.py` untouched (all 3 tests pass); nothing was thrown away.

# Project Analysis: `job-feed-starter`

## 1. Project Overview

`job-feed-starter` is a small Python practice repository for a hiring task. It takes a dataset of fictional job postings (`data/jobs.json`, 325 posts per `README.md`), cleans and deduplicates the listings, normalizes city names, and filters for fresher-friendly roles (0–1 years of experience, "Fresher", or "Internship").

### Repository Structure

- `README.md` — High-level overview and test instructions (`pip install pytest && pytest -q`).
- `ISSUE.md` — Task requirements across bug fixes, backend, frontend, and `NOTES.md`.
- `jobfeed/__init__.py` — Empty package marker.
- `jobfeed/feed.py` — Core data loading, cleaning, deduplication, and fresher-filtering logic.
- `data/jobs.json` — Dataset of job postings with fields: `id`, `title`, `company`, `city`, `experience`, `posted_on`, and `url`.
- `tests/test_feed.py` — Pytest suite with 3 unit tests covering city normalization, experience parsing, and deduplication.

---

## 2. Current Implementation & Identified Bugs

All 3 tests in `tests/test_feed.py` fail against the current `jobfeed/feed.py` implementation due to the following issues:

1. **Case-sensitive city alias lookup (`normalize_city` in `jobfeed/feed.py`)**
   - `CITY_ALIASES` uses lowercase keys (`"bangalore"`, `"gurgaon"`, `"delhi"`, `"navi mumbai"`).
   - `normalize_city(city)` only calls `city.strip()` without lowercasing before looking up `CITY_ALIASES`.
   - As a result, `"Bangalore"` misses `"bangalore"` and falls back to `c.title()` (`"Bangalore"` instead of `"Bengaluru"`).

2. **Wrong number selected in experience parsing (`min_years` in `jobfeed/feed.py`)**
   - When `"fresher"` or `"intern"` is not in `experience.lower()`, `min_years` extracts all integers via `re.findall(r"\d+", e)` and returns `int(nums[-1])` (the **last/highest** number).
   - Consequently, `"0-2 yrs"` returns `2` instead of `0`, and `"1-3 years"` returns `3` instead of `1`.
   - Because `is_fresher(job)` checks `y is not None and y <= 1`, valid fresher posts like `"0-2 yrs"` and `"1-3 years"` are wrongly excluded from `fresher_feed`.

3. **Case-sensitive and tracking-param-sensitive deduplication (`dedupe` in `jobfeed/feed.py`)**
   - `dedupe(jobs)` builds keys as `rd problem?(j["company"], j["title"], j["city"])` using raw strings.
   - Posts with differing casing (e.g., `"Data Analyst"` vs `"DATA ANALYST"`, `"Pune"` vs `"pune"`) or city aliases (e.g., `"Delhi"` vs `"New Delhi"`) are treated as distinct.
   - `test_dedupe_ignores_case_and_tracking_params` also highlights tracking query parameters on `url` (e.g., `https://x/1` vs `https://x/1?utm_source=feed`), which should be normalized/ignored when deduplicating.

4. **File encoding note (`load` in `jobfeed/feed.py`)**
   - `open(path)` uses the platform default encoding rather than explicitly specifying `encoding="utf-8"`.

---

## 3. What Needs to Be Done

Per `ISSUE.md`, the following tasks are required:

### A. Fix Core Bugs (`jobfeed/feed.py`)
Make all tests in `tests/test_feed.py` pass **without editing `tests/test_feed.py`**, and preserve all existing function names for hidden evaluation tests:
- **`normalize_city(city)`**: Lowercase the stripped input before checking `CITY_ALIASES`, falling back to `c.title()` when no alias matches.
- **`min_years(experience)`**: Return the smallest integer found (e.g., `min(int(n) for n in nums)` or `int(nums[0])`) instead of `int(nums[-1])`.
- **`dedupe(jobs)`**: Normalize case (and whitespace/city aliases) in the deduplication key, and strip tracking/query parameters when comparing URLs so duplicates with `?utm_source=...` are collapsed.

### B. Backend Track
- Add `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py`:
  - Clean/dedupe jobs and normalize city names.
  - Filter by `fresher_only` when `True`.
  - Filter by `city` (case-insensitive / alias-normalized) when provided.
  - Filter by `role_contains` (case-insensitive substring match on `title`) when provided.
  - Return results sorted newest first (`posted_on` descending).
- Expose a small HTTP endpoint `GET /jobs?city=Pune&q=analyst` (using any framework, e.g., FastAPI, Flask, or standard library `http.server`) returning JSON sorted newest first.

### C. Frontend Track
- Build a single mobile-first web page that displays the fresher feed from `data/jobs.json`.
- Include:
  - A **city filter**
  - A **search box**
- Deploy the page (e.g., Vercel, Netlify, or GitHub Pages) and share the deployment link.

### D. Documentation (`NOTES.md`)
- Create `NOTES.md` in the project root summarizing:
  - What broke
  - What you changed
  - Anything you threw away
- Keep it to a **maximum of 10 lines**.

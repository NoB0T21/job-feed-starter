# Notes

**What broke:**
- `normalize_city` was case-sensitive (`"Bangalore"` missed `"bangalore"`).
- `min_years` returned `nums[-1]` instead of the minimum, dropping `"0-2 yrs"` and `"1-3 years"` fresher posts.
- `dedupe` used raw unnormalized strings, missing case and city-alias duplicates.

**What changed:**
- Fixed `normalize_city`, `min_years`, and `dedupe`, and added `search()` (newest first) in `jobfeed/feed.py`.
- Added Django `GET /jobs` API, mobile-first frontend UI, and Vercel deployment setup.
- **Thrown away:** Nothing thrown away; `tests/test_feed.py` was kept untouched.

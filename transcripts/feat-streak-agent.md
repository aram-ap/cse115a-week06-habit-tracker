I added `GET /habits/{id}/streak` on `feat/streak`, plus 8 tests. All three checks pass: pytest (11/11), black (no changes needed) and ruff (clean). Nothing is committed yet.

**How it works (`main.py`):**
- The endpoint returns `{"habit_id": ..., "streak": N}`, or a 404 for a habit that doesn't exist, the same as the checkin endpoint.
- The counting is in a separate function, `compute_streak(days, as_of)`. It starts at `as_of` and counts back one day at a time while each day has a check-in.
- Today's date comes from a small `today()` function, so tests can fix the date instead of depending on the real clock.

**Choices I made where the task description is silent:**
- If there's no check-in today, the streak is 0, even if yesterday had one. This follows "up to and including today" literally. Many habit apps instead keep yesterday's streak alive until the day ends; that would be a one-line change if you prefer it.
- Logging the same day twice still counts as one day.
- Check-ins dated in the future are ignored.
- Check-ins with an invalid date are skipped instead of causing an error. The API currently accepts any text as `day` (task 2 fixes that).

**Tests (`test_main.py`):**
- Three days in a row ending today → 3
- A gap stops the count
- No check-in today → 0
- No check-ins at all → 0
- Duplicates and future dates are ignored
- An unknown habit returns 404
- A streak across a month boundary counts correctly
- Invalid dates are skipped

Pytest printed one warning from a library (Starlette suggests switching from `httpx` to `httpx2`). It comes from the installed packages, not this change.

I've added validation to both endpoints, and all three checks pass: pytest (21 passed), black (no changes needed) and ruff (no issues).

**What gets rejected, in `main.py`:**
- **Habit names** on `POST /habits`: empty or whitespace-only names now get a 422 with `"habit name must not be empty"`. Valid names are trimmed before saving, so `"  Meditate  "` is stored as `"Meditate"`.
- **Check-in days** on `POST /habits/{id}/checkin`:
  - Anything not written exactly as `YYYY-MM-DD` gets a 422 with `"day must be an ISO date in YYYY-MM-DD format"`. That covers `2026/09/22`, `2026-9-22`, `20260922` and values with a time like `T10:00`. I kept the format strict because days are stored as text and sorted with `ORDER BY day`, so they all need the same shape.
  - Dates in the right format that don't exist, like `2026-02-30` or `2025-02-29`, get a 422 with `"day '…' is not a valid calendar date"`.

I used 422 rather than 400 because that's what FastAPI already returns when a request body fails validation, so these errors look the same as a missing field. The client sees each message after a `"Value error, "` prefix that FastAPI adds.

**New tests in `test_main.py`:**
- **Names:** empty and whitespace-only names are rejected, a missing name is rejected, and surrounding spaces are trimmed.
- **Days:** a set of badly formatted days and impossible dates are rejected, a real leap day (`2028-02-29`) is accepted, and a missing day is rejected.
- **Nothing saved:** after a rejected check-in, the habit's check-in list is still empty.

Like the existing tests, the new ones write to the real `habits.db` file. That was already the case before this change, so I left it alone.

I haven't committed anything; the changes are only in your working copy on `feat/validation`.

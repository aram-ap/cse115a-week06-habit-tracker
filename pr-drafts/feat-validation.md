## Problem
`POST /habits` accepted empty or whitespace-only names, and `POST /habits/{id}/checkin`
accepted any string as `day` (`"yesterday"`, `"2026/09/22"`, `"2026-02-30"`). Bad days
break `ORDER BY day`, which compares text, and any future date math such as streaks.

## Approach
- Pydantic `field_validator`s on the request models, so FastAPI returns **422** with a
  clear message, consistent with its existing validation errors.
- `name`: stripped. Empty → `habit name must not be empty`. Over 100 characters →
  `habit name must be at most 100 characters`.
- `day`: must be exactly `YYYY-MM-DD` (ASCII digits) **and** a real calendar date. Wrong
  format → `day must be an ISO date in YYYY-MM-DD format`. An impossible date like
  `2026-02-30` → `day '2026-02-30' is not a valid calendar date`.

## Testing
- `./check.sh` (black, ruff, pytest): 23 passed.
- New tests cover:
  - empty, whitespace-only, missing and over-100-character names, plus trimming
  - badly formatted days, impossible dates, a real leap day and non-ASCII digits
  - a rejected check-in is not saved

## Tradeoffs and follow-ups
- 422 rather than 400, to match FastAPI's existing validation responses. Messages carry
  Pydantic's `"Value error, "` prefix.
- Future dates are still accepted. Rejecting them needs the user's time zone, which isn't
  available.
- Duplicate check-ins for the same day are still allowed (out of scope here). The streak
  PR treats duplicates as one day.

## Manual review: what I changed in the agent's diff
1. `\d` became `[0-9]`. `\d` matches non-ASCII digits (`٢٠٢٦-٠٩-٢٢`), which then failed
   with the misleading "not a valid calendar date" message.
2. Added a 100-character limit on names. There was no upper bound.

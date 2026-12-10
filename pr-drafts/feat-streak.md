## Problem
There was no way to see how consistent a habit is. Task 1 asks for
`GET /habits/{id}/streak`: the current run of consecutive check-in days, up to and
including today.

## Approach
- `compute_streak(days, as_of)` is a pure function: it parses the days into a set and walks
  backwards one day at a time.
- `today()` is wrapped in a function so tests can pin the date.
- The response is `{"habit_id": 1, "streak": 3}`. An unknown habit returns **404**.
- **Grace for today:** if today has no check-in yet, counting starts from yesterday, so a
  streak isn't shown as broken until a full day is missed.

## Testing
- `./check.sh` (black, ruff, pytest): 12 passed.
- New tests:
  - 3 consecutive days ending today
  - a gap stops the count
  - streak still alive before today's check-in
  - 0 after missing a full day
  - no check-ins at all
  - duplicates and future days ignored
  - 404 for an unknown habit
  - crossing a month boundary
  - malformed stored days skipped

## Tradeoffs and follow-ups
- "Today" is the **server's** local date. A user in another time zone can see an
  off-by-one result around midnight. The proper fix is to accept the client's date or
  time zone.
- Loads every check-in for the habit. Fine at this scale; later, query only the most
  recent N days.
- The month-boundary and malformed-day cases test `compute_streak` directly (unit
  tests); the rest go through the HTTP API.

## Manual review: what I changed in the agent's diff
1. **Semantics.** The agent returned `0` whenever today had no check-in yet, so a user with
   a 30-day streak saw `0` every morning until they checked in. I changed this to count
   from yesterday while today is still pending. I replaced the
   `test_streak_zero_without_checkin_today` test with "still alive before today's
   check-in" and "0 after missing a full day".

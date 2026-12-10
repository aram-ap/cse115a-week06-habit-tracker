from datetime import date

from fastapi.testclient import TestClient

import main
from main import app, compute_streak

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


FIXED_TODAY = date(2026, 9, 22)


def _habit_with_checkins(days):
    hid = client.post("/habits", json={"name": "Meditate"}).json()["id"]
    for d in days:
        assert client.post(f"/habits/{hid}/checkin", json={"day": d}).status_code == 200
    return hid


def test_streak_consecutive_days_including_today(monkeypatch):
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins(["2026-09-20", "2026-09-21", "2026-09-22"])
    r = client.get(f"/habits/{hid}/streak")
    assert r.status_code == 200
    assert r.json() == {"habit_id": hid, "streak": 3}


def test_streak_stops_at_gap(monkeypatch):
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins(["2026-09-18", "2026-09-19", "2026-09-21", "2026-09-22"])
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 2


def test_streak_still_alive_before_todays_checkin(monkeypatch):
    # Checked in through yesterday; today is still pending, so the streak isn't broken yet.
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins(["2026-09-20", "2026-09-21"])
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 2


def test_streak_zero_after_missing_a_full_day(monkeypatch):
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins(["2026-09-19", "2026-09-20"])  # nothing on 09-21 or 09-22
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 0


def test_streak_zero_with_no_checkins(monkeypatch):
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins([])
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 0


def test_streak_ignores_duplicates_and_future_days(monkeypatch):
    monkeypatch.setattr(main, "today", lambda: FIXED_TODAY)
    hid = _habit_with_checkins(["2026-09-22", "2026-09-22", "2026-09-21", "2026-09-23"])
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 2


def test_streak_unknown_habit_404():
    assert client.get("/habits/99999/streak").status_code == 404


def test_compute_streak_crosses_month_boundary():
    days = ["2026-09-30", "2026-10-01", "2026-10-02"]
    assert compute_streak(days, date(2026, 10, 2)) == 3


def test_compute_streak_skips_malformed_days():
    assert compute_streak(["not-a-date", "2026-09-22"], FIXED_TODAY) == 1

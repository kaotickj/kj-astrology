from datetime import datetime, timezone
import pytest
from kj_astrology.birthtime import birth_time_candidates, describe_candidate

@pytest.mark.parametrize("local, expected", [
    (datetime(2000, 1, 1, 12), datetime(2000, 1, 1, 17, tzinfo=timezone.utc)),
    (datetime(2000, 7, 1, 12), datetime(2000, 7, 1, 16, tzinfo=timezone.utc)),
    (datetime(2000, 1, 1, 0), datetime(2000, 1, 1, 5, tzinfo=timezone.utc)),
])
def test_local_time_conversion(local, expected):
    candidates = birth_time_candidates(local, "America/New_York")
    assert len(candidates) == 1
    assert candidates[0].astimezone(timezone.utc) == expected

def test_repeated_time():
    candidates = birth_time_candidates(datetime(2024, 11, 3, 1, 30), "America/New_York")
    assert [x.astimezone(timezone.utc).hour for x in candidates] == [5, 6]
    assert "UTC-04:00" in describe_candidate(candidates[0])
    assert "UTC-05:00" in describe_candidate(candidates[1])

def test_nonexistent_time():
    assert birth_time_candidates(datetime(2024, 3, 10, 2, 30), "America/New_York") == ()

def test_half_hour_offset_and_day_rollover():
    candidate, = birth_time_candidates(datetime(2000, 1, 1, 0, 15), "Asia/Kolkata")
    assert candidate.astimezone(timezone.utc) == datetime(1999, 12, 31, 18, 45, tzinfo=timezone.utc)

@pytest.mark.parametrize("name", ["", "Not/A_Zone"])
def test_invalid_zone(name):
    with pytest.raises(ValueError):
        birth_time_candidates(datetime(2000, 1, 1), name)

def test_ui_local_time_and_zone(monkeypatch):
    from PySide6.QtWidgets import QApplication, QInputDialog
    from PySide6.QtCore import QDate, QTime
    from kj_astrology.app import Window
    app = QApplication.instance() or QApplication([])
    window = Window()
    window.birth_date.setDate(QDate(2024, 11, 3))
    window.birth_time.setTime(QTime(1, 30))
    window.birth_zone.setCurrentText("America/New_York")
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: (a[3][1], True))
    assert window.resolve_birth_time().astimezone(timezone.utc).hour == 6
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("", False))
    assert window.resolve_birth_time() is None
    window.close()

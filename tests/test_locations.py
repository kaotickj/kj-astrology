import io
import json
from urllib.parse import parse_qs, urlparse
import pytest
from kj_astrology.locations import parse_places, search_places

ROWS = [
    {"name": "Springfield", "admin1": "Illinois", "country": "United States",
     "latitude": 39.7817, "longitude": -89.6501, "timezone": "America/Chicago"},
    {"name": "Springfield", "admin1": "Massachusetts", "country": "United States",
     "latitude": 42.1015, "longitude": -72.5898, "timezone": "America/New_York"},
]

def test_distinguish_same_name_places():
    a, b = parse_places({"results": ROWS})
    assert a.label == "Springfield, Illinois, United States"
    assert a.latitude == 39.7817 and a.longitude == -89.6501
    assert b.region == "Massachusetts" and b.timezone == "America/New_York"

def test_empty_and_invalid_coordinates():
    assert parse_places({}) == ()
    assert parse_places({"results": [{"name": "bad", "latitude": "nan", "longitude": 0},
                                     {"name": "bad", "latitude": 0, "longitude": 181}]}) == ()
    with pytest.raises(ValueError):
        parse_places({"error": True})
    with pytest.raises(ValueError):
        parse_places({"results": "bad"})

def test_request_only_sends_location():
    def opener(request, timeout):
        parsed = urlparse(request.full_url)
        assert parsed.scheme == "https"
        assert parsed.hostname == "geocoding-api.open-meteo.com"
        params = parse_qs(parsed.query)
        assert params == {"name": ["Springfield, Illinois"], "count": ["20"],
                          "language": ["en"], "format": ["json"]}
        assert timeout == 8
        return io.BytesIO(json.dumps({"results": ROWS}).encode())
    assert len(search_places(" Springfield, Illinois ", opener=opener)) == 2

def test_reject_empty_query():
    with pytest.raises(ValueError):
        search_places(" ")

def test_select_place_populates_window(monkeypatch):
    from PySide6.QtWidgets import QApplication, QDialog
    from kj_astrology import app
    qt = QApplication.instance() or QApplication([])
    place = parse_places({"results": ROWS})[0]
    class FakeDialog:
        selected_place = place
        def __init__(self, parent):
            pass
        def exec(self):
            return QDialog.DialogCode.Accepted
    monkeypatch.setattr(app, "LocationDialog", FakeDialog)
    window = app.Window()
    original = (window.birth_date.date(), window.birth_time.time())
    window.lookup_birthplace()
    assert window.lat.value() == place.latitude
    assert window.lon.value() == place.longitude
    assert place.label in window.birthplace.text()
    assert (window.birth_date.date(), window.birth_time.time()) == original
    assert window.birth_zone.currentText() == place.timezone
    window.lat.setValue(20.0)
    assert "Manual" in window.birthplace.text()
    assert not window.birth_zone.currentText()
    window.close()

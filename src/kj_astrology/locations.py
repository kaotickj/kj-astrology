"""Optional online birthplace lookup. Only the explicit search text is transmitted."""
from dataclasses import dataclass
import json
import math
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ENDPOINT = "https://geocoding-api.open-meteo.com/v1/search"
MAX_RESPONSE = 1024 * 1024

@dataclass(frozen=True)
class Place:
    name: str
    region: str
    country: str
    latitude: float
    longitude: float
    timezone: str = ""
    district: str = ""

    @property
    def label(self):
        parts = list(dict.fromkeys(p for p in
                     (self.name, self.district, self.region, self.country) if p))
        return ", ".join(parts)

def parse_places(payload):
    if not isinstance(payload, dict):
        raise ValueError("Invalid location service response.")
    if payload.get("error"):
        raise ValueError("The location service rejected this search.")
    rows = payload.get("results", [])
    if not isinstance(rows, list):
        raise ValueError("Invalid location service results.")
    places = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        try:
            lat, lon = float(row["latitude"]), float(row["longitude"])
            name = row["name"]
            if not isinstance(name, str) or not name.strip():
                continue
            if not math.isfinite(lat) or not math.isfinite(lon):
                continue
            # Keep within the existing natal calculator's supported bounds.
            if not -89.9999 <= lat <= 89.9999 or not -180 <= lon <= 180:
                continue
            def field(key):
                val = row.get(key)
                return val if isinstance(val, str) else ""
            place = Place(name, field("admin1"), field("country"), lat, lon,
                          field("timezone"), field("admin2"))
            if place not in places:
                places.append(place)
        except (KeyError, ValueError, TypeError, OverflowError):
            continue
    return tuple(places[:20])

def search_places(query, *, opener=None):
    query = query.strip()
    if not 2 <= len(query) <= 150:
        raise ValueError("Enter a place name or postal code (2–150 characters).")
    url = ENDPOINT + "?" + urlencode({"name": query, "count": 20,
                                      "language": "en", "format": "json"})
    request = Request(url, headers={"Accept": "application/json",
                                   "User-Agent": "KJ-Astrology/0.1"})
    with (opener or urlopen)(request, timeout=8) as response:
        raw = response.read(MAX_RESPONSE + 1)
    if len(raw) > MAX_RESPONSE:
        raise ValueError("Location service response exceeds the size limit.")
    return parse_places(json.loads(raw))

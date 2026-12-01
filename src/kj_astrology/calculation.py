"""Pure chart calculations, using explicitly selected Moshier ephemeris."""
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import combinations
import math
import swisseph as swe

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
BODIES = {"Sun": swe.SUN, "Moon": swe.MOON, "Mercury": swe.MERCURY,
          "Venus": swe.VENUS, "Mars": swe.MARS, "Jupiter": swe.JUPITER,
          "Saturn": swe.SATURN, "Uranus": swe.URANUS, "Neptune": swe.NEPTUNE,
          "Pluto": swe.PLUTO}
HOUSE_SYSTEMS = {"Placidus": b"P", "Equal": b"E", "Whole sign": b"W",
                 "Koch": b"K", "Regiomontanus": b"R", "Campanus": b"C"}
ASPECTS = {"Conjunction": (0, 8), "Sextile": (60, 5), "Square": (90, 7),
           "Trine": (120, 7), "Opposition": (180, 8)}

@dataclass(frozen=True)
class Position:
    name: str
    longitude: float
    speed: float

    @property
    def sign(self):
        return SIGNS[int(self.longitude % 360 // 30)]

    @property
    def display(self):
        minutes = int((self.longitude % 30) * 60)
        return f"{minutes // 60:02d}°{minutes % 60:02d}′ {self.sign}"

@dataclass(frozen=True)
class Aspect:
    first: str
    second: str
    kind: str
    orb: float

@dataclass(frozen=True)
class Chart:
    name: str
    utc: datetime
    latitude: float
    longitude: float
    system: str
    planets: tuple[Position, ...]
    cusps: tuple[float, ...]
    ascendant: float
    mc: float
    aspects: tuple[Aspect, ...]

def distance(a, b):
    return abs((a - b + 180) % 360 - 180)

def find_aspects(planets):
    found = []
    for a, b in combinations(planets, 2):
        separation = distance(a.longitude, b.longitude)
        for kind, (angle, limit) in ASPECTS.items():
            orb = abs(separation - angle)
            if orb <= limit:
                found.append(Aspect(a.name, b.name, kind, orb))
    return tuple(found)

def calculate(name, instant, latitude, longitude, system="Placidus"):
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError("An explicit timezone is required.")
    if not math.isfinite(latitude) or not math.isfinite(longitude):
        raise ValueError("Coordinates must be finite.")
    if not -90 < latitude < 90 or not -180 <= longitude <= 180:
        raise ValueError("Latitude must be between -90 and 90 (exclusive); longitude between -180 and 180.")
    if system not in HOUSE_SYSTEMS:
        raise ValueError("Unsupported house system.")
    utc = instant.astimezone(timezone.utc)
    if not 1800 <= utc.year <= 2399:
        raise ValueError("Development preview supports years 1800–2399.")
    hour = utc.hour + utc.minute / 60 + (utc.second + utc.microsecond / 1e6) / 3600
    jd = swe.julday(utc.year, utc.month, utc.day, hour, swe.GREG_CAL)
    planets = []
    for planet, body in BODIES.items():
        values, flags = swe.calc_ut(jd, body, swe.FLG_MOSEPH | swe.FLG_SPEED)
        if not flags & swe.FLG_MOSEPH:
            raise ValueError("Requested Moshier ephemeris was not used.")
        planets.append(Position(planet, values[0] % 360, values[3]))
    try:
        cusps, angles = swe.houses_ex(jd, latitude, longitude, HOUSE_SYSTEMS[system])
    except swe.Error as exc:
        raise ValueError("House calculation failed; choose a supported house system for this latitude.") from exc
    positions = tuple(planets)
    return Chart(name, utc, latitude, longitude, system, positions, tuple(cusps),
                 angles[0], angles[1], find_aspects(positions))

def house_of(longitude, cusps):
    for i, start in enumerate(cusps):
        span = (cusps[(i + 1) % 12] - start) % 360
        if (longitude - start) % 360 < span:
            return i + 1
    raise ValueError("Invalid house cusps.")

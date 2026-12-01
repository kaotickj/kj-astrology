"""Resolve civil birth times to UTC without guessing at clock transitions."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

def zone_names():
    return sorted(available_timezones())

def birth_time_candidates(local: datetime, zone_name: str) -> tuple[datetime, ...]:
    """Return valid aware local times, ordered by UTC instant (0, 1, or 2)."""
    if local.tzinfo is not None:
        raise ValueError("Birth time must be a local wall-clock time.")
    zone_name = zone_name.strip()
    if not zone_name:
        raise ValueError("Choose the time zone of the birthplace.")
    try:
        zone = ZoneInfo(zone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("Choose a valid birthplace time zone from the list.") from exc
    candidates = {}
    for fold in (0, 1):
        aware = local.replace(tzinfo=zone, fold=fold)
        utc = aware.astimezone(timezone.utc)
        # Attaching a zone alone does not detect skipped local times.
        if utc.astimezone(zone).replace(tzinfo=None) == local:
            candidates[utc] = aware
    return tuple(candidates[utc] for utc in sorted(candidates))

def describe_candidate(aware: datetime) -> str:
    offset = aware.strftime("%z")
    # Historical offsets can include seconds; retain them if present.
    formatted = offset[:3] + ":" + offset[3:5]
    if len(offset) > 5:
        formatted += ":" + offset[5:]
    utc = aware.astimezone(timezone.utc)
    return f"{aware.tzname()} (UTC{formatted}) — {utc:%Y-%m-%d %H:%M:%S} UTC"

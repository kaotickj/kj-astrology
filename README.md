# KJ Astrology

A modern, offline Python reconstruction of RF Astro and RFInterp, combining chart calculation, visualization and historical interpretations in one application.

## Development preview

Python 3.11+ on Linux or Windows:
```sh
python -m venv .venv
# Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
kj-astrology
```

Enter a birth instant in UTC, geographic latitude and east-positive longitude, select a house system, and calculate. The chart wheel, positions, aspects and preliminary historical planet keywords appear together. Export the chart to PNG, SVG or PDF.

This first increment is not a replacement for all legacy features. Local time conversion, saved profiles, natal placement-specific interpretations, multiple wheels, transits, progressions, returns, planetary hours and installers remain outstanding. See ROADMAP.md.

Astrological interpretations are historical symbolic traditions, not scientifically established predictions or medical advice.

## Licensing gate

Swiss Ephemeris / pyswisseph is offered under AGPL or professional licensing. This private development preview must not be distributed until the owner selects a compatible licensing route and required notices/source obligations are implemented. No legacy executable, font or interpretation database is included.

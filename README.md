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

Enter the birth date and local AM/PM time, select the birthplace using the optional location lookup (or enter coordinates and select the time zone manually), choose a house system, and calculate. UTC conversion occurs internally using historical IANA time zone rules. See [birthplace lookup](docs/birthplace-lookup.md). The chart wheel, positions, aspects and preliminary historical planet keywords appear together. Export the chart to PNG, SVG or PDF.

This first increment is not a replacement for all legacy features. Saved profiles, natal placement-specific interpretations, multiple wheels, transits, progressions, returns, and planetary hours remain outstanding. See ROADMAP.md.

Astrological interpretations are historical symbolic traditions, not scientifically established predictions or medical advice.

## Linux installer

A Debian 13 amd64 development-preview package is built and installation-tested by the Linux installer workflow. See [installer instructions](packaging/linux/README.md) and [Actions](https://github.com/kaotickj/kj-astrology/actions/workflows/linux-installer.yml). Other distributions are not yet verified.

## Windows portable

Extract the Windows x64 ZIP from the [releases page](https://github.com/kaotickj/kj-astrology/releases) and open `KJ-Astrology.exe`. See the [portable build and license information](packaging/windows/README.md).

## License

KJ Astrology is free and open-source software under the GNU Affero General Public License, version 3 only (AGPL-3.0-only). See [LICENSE](LICENSE). No commercial Swiss Ephemeris license is planned. Historical source material is separately identified in [SOURCES.md](SOURCES.md); third-party software retains its own licensing terms. See [NOTICE.md](NOTICE.md) for attribution and release requirements. No legacy executable, font or interpretation database is included.

# KJ Astrology for Windows

Extract the whole ZIP and open `KJ-Astrology.exe` inside the extracted folder. Keep the `_internal` folder beside the executable. The package is a Windows x64 development preview and runs without a separate Python installation.

For an offline chart, enter coordinates and select a time zone manually. The optional birthplace lookup contacts the service described in the project README.

## Source and library replacement

KJ Astrology and the bundled Swiss Ephemeris extension follow the AGPL route described in `NOTICE.md`. The exact application source and upstream Swiss Ephemeris archive are in `source/`. The unmodified Qt, PySide6 and Shiboken source archives are also included. `source/UPSTREAM.txt` lists the exact CPython and OpenSSL sources. Copyright and license notices, dependency versions, and bundled Qt DLL names are in `licenses/`.

Qt Core, GUI, Network, SVG and Widgets are dynamically loaded through LGPL Qt and PySide6 libraries. The executable does not require signed copies of those libraries. ABI-compatible replacements can be installed in the corresponding `_internal/PySide6/` and `_internal/shiboken6/` locations. To build with a different compatible release or your own builds, unpack the application source, use 64-bit Python 3.11, and substitute the desired compatible Qt for Python and Shiboken wheels in `packaging/windows/requirements.txt` or install them into your build environment before packaging. The rest of the package can be rebuilt from source with the supplied instructions.

## Build the ZIP

On Windows, open PowerShell in the repository with 64-bit Python 3.11 and run these commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install --only-binary=:all: -r packaging/windows/requirements.txt
$env:PYTHONPATH = "src"
$env:MPLBACKEND = "Agg"
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python packaging/windows/package.py
```

The packager runs a native smoke test before writing the portable ZIP and its SHA-256 checksum to `dist/windows/`. The smoke test creates a chart, checks IANA time zone data, and exports a PNG.

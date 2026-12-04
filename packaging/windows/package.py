"""Build the portable Windows folder, check it, and produce a release ZIP."""
from hashlib import file_digest
from importlib.metadata import distributions
from pathlib import Path, PurePosixPath
import os
import platform
import shutil
import ssl
import subprocess
import sys
import tarfile
import tomllib
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[2]
WINDOWS = ROOT / "packaging" / "windows"
OUTPUT = ROOT / "dist" / "windows"
WORK = ROOT / "build" / "windows"
QT_SOURCE = "https://download.qt.io/archive/qt/6.8/6.8.3/submodules/"
PYSIDE_SOURCE = ("https://download.qt.io/official_releases/QtForPython/pyside6/"
                 "PySide6-6.8.3-src/")
QT_ARCHIVES = (
    (QT_SOURCE, "qtbase-everywhere-src-6.8.3.tar.xz",
     "56001b905601bb9023d399f3ba780d7fa940f3e4861e496a7c490331f49e0b80"),
    (QT_SOURCE, "qtsvg-everywhere-src-6.8.3.tar.xz",
     "35eb516460f00f264eb504baa253432384351cf23fb9980a5857190e8deef438"),
    (PYSIDE_SOURCE, "pyside-setup-everywhere-src-6.8.3.tar.xz",
     "d2c896f7f1a6a7ea4c9f98cfe317272fd139703ddf612b86999f09e48aeef0e6"),
)
QT_PLUGINS = {"qwindows.dll", "qoffscreen.dll", "qmodernwindowsstyle.dll", "qsvg.dll", "qsvgicon.dll"}


def run(*command, **options):
    subprocess.run(command, check=True, cwd=ROOT, **options)


def hash_file(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def download(url, destination):
    with urlopen(url, timeout=45) as response, destination.open("wb") as stream:
        shutil.copyfileobj(response, stream)


def is_notice(parts):
    name = parts[-1].lower()
    if name.endswith((".py", ".pyc")):
        return False
    return "LICENSES" in parts or name.startswith(("license", "copying", "notice", "copyright"))


def copy_qt_sources(destination, notices):
    for base_url, filename, checksum in QT_ARCHIVES:
        source = destination / filename
        download(base_url + filename, source)
        if hash_file(source) != checksum:
            raise ValueError(f"Unexpected checksum for {filename}")
        # Keep the original source paths so each attribution can be traced to its component.
        with tarfile.open(source, "r|xz") as archive:
            for member in archive:
                relative = PurePosixPath(member.name)
                if not member.isfile() or relative.is_absolute() or ".." in relative.parts:
                    continue
                if not is_notice(relative.parts) and relative.name != "qt_attribution.json":
                    continue
                target = notices / "Qt" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source_file, target.open("wb") as output:
                    shutil.copyfileobj(source_file, output)


def prune_optional_qt_components(package_dir):
    internal = package_dir / "_internal"
    pyside = internal / "PySide6"
    for plugin in (pyside / "plugins").rglob("*.dll"):
        if plugin.name not in QT_PLUGINS:
            plugin.unlink()
    (pyside / "opengl32sw.dll").unlink(missing_ok=True)
    # These libraries support Qt's optional TLS plugin. Birthplace lookup uses Python's TLS stack.
    for library in ("libcrypto-3.dll", "libssl-3.dll"):
        (internal / library).unlink(missing_ok=True)


def copy_dependency_notices(destination):
    records = ["Build dependency inventory", ""]
    for dist in sorted(distributions(), key=lambda item: (item.metadata["Name"] or "").lower()):
        name = dist.metadata["Name"]
        if not name:
            continue
        records.append(f"{name}=={dist.version}  https://pypi.org/project/{name}/{dist.version}/")
        for item in dist.files or ():
            if item.is_absolute() or ".." in item.parts:
                continue
            if not is_notice(item.parts):
                continue
            source = dist.locate_file(item)
            if source.is_file():
                target = destination / name / item
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    (destination / "DEPENDENCIES.txt").write_text("\n".join(records) + "\n", encoding="utf-8")


def package():
    if sys.platform != "win32" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise SystemExit("Build this package with Windows x64 Python.")
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    label = version.replace(".dev", "-dev")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--onedir", "--windowed", "--disable-windowed-traceback", "--name", "KJ-Astrology",
        "--paths", str(ROOT / "src"), "--collect-data", "tzdata",
        "--distpath", str(WORK / "portable"), "--workpath", str(WORK / "pyinstaller"),
        "--specpath", str(WORK), str(WINDOWS / "launch.py"))
    package_dir = WORK / "portable" / "KJ-Astrology"
    prune_optional_qt_components(package_dir)
    result = WORK / "portable-self-test.txt"
    result.unlink(missing_ok=True)
    try:
        run(str(package_dir / "KJ-Astrology.exe"), "--self-test", str(result), timeout=45,
            env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    finally:
        if result.is_file():
            print(result.read_text(encoding="utf-8").strip())
    if not result.is_file():
        raise RuntimeError("The packaged smoke test produced no result.")

    for file in ("LICENSE", "NOTICE.md", "SOURCES.md", "README.md"):
        shutil.copy2(ROOT / file, package_dir)
    shutil.copy2(WINDOWS / "README.md", package_dir / "START-HERE.md")
    sources = package_dir / "source"
    sources.mkdir(exist_ok=True)
    run("git", "archive", "--format=zip", "--prefix=kj-astrology/",
        "-o", str(sources / "kj-astrology-source.zip"), "HEAD")
    run(sys.executable, "-m", "pip", "download", "--no-deps", "--no-binary=:all:",
        "--dest", str(sources), "pyswisseph==2.10.3.2")
    swiss = sources / "pyswisseph-2.10.3.2.tar.gz"
    assert hash_file(swiss) == "c54c305e83dbd5d2b71e58d8a69d8ee41de24c4d3328ce09e2af860a3537624d"
    notices = package_dir / "licenses"
    notices.mkdir(exist_ok=True)
    shutil.copy2(WINDOWS / "LGPL-3.txt", notices)
    shutil.copy2(WINDOWS / "GPL-3.txt", notices)
    shutil.copy2(Path(sys.base_prefix) / "LICENSE.txt", notices / "CPython-LICENSE.txt")
    copy_dependency_notices(notices)
    copy_qt_sources(sources, notices)
    openssl_version = ssl.OPENSSL_VERSION.split()[1]
    openssl_source = f"https://github.com/openssl/openssl/tree/openssl-{openssl_version}"
    download(f"https://raw.githubusercontent.com/openssl/openssl/openssl-{openssl_version}/LICENSE.txt",
             notices / "OpenSSL-LICENSE.txt")
    (sources / "UPSTREAM.txt").write_text(
        "The application snapshot and Swiss Ephemeris source are included here.\n"
        f"Unmodified Qt 6.8.3 module sources included from {QT_SOURCE}\n"
        f"Unmodified PySide6 and Shiboken 6.8.3 source included from {PYSIDE_SOURCE}\n"
        f"CPython {platform.python_version()} source: "
        f"https://www.python.org/ftp/python/{platform.python_version()}/\n"
        f"OpenSSL {openssl_version} source: {openssl_source}\n"
        "See licenses/DEPENDENCIES.txt for other exact versions and their source pages.\n",
        encoding="utf-8",
    )
    qt_dlls = sorted(path.relative_to(package_dir).as_posix() for path in package_dir.rglob("Qt6*.dll"))
    assert any(name.endswith("/Qt6Core.dll") for name in qt_dlls)
    assert any(package_dir.rglob("qwindows.dll"))
    (notices / "QT-RUNTIME.txt").write_text("\n".join(qt_dlls) + "\n", encoding="utf-8")

    zip_path = Path(shutil.make_archive(str(OUTPUT / f"KJ-Astrology-{label}-windows-x64"),
                                       "zip", package_dir.parent, package_dir.name))
    (OUTPUT / "SHA256SUMS-windows.txt").write_text(
        f"{hash_file(zip_path)}  {zip_path.name}\n", encoding="utf-8"
    )


if __name__ == "__main__":
    package()

"""Build the portable Windows folder, check it, and produce a release ZIP."""
from hashlib import file_digest
from importlib.metadata import distributions
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tomllib


ROOT = Path(__file__).resolve().parents[2]
WINDOWS = ROOT / "packaging" / "windows"
OUTPUT = ROOT / "dist" / "windows"
WORK = ROOT / "build" / "windows"
QT_SOURCE = "https://download.qt.io/archive/qt/6.8/6.8.3/submodules/"
PYSIDE_SOURCE = ("https://download.qt.io/official_releases/QtForPython/pyside6/"
                 "PySide6-6.8.3-src/pyside-setup-everywhere-src-6.8.3.tar.xz")


def run(*command, **options):
    subprocess.run(command, check=True, cwd=ROOT, **options)


def hash_file(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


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
            if not any(part.lower().startswith(("license", "copying", "notice")) for part in item.parts):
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
        "--onedir", "--windowed", "--name", "KJ-Astrology",
        "--paths", str(ROOT / "src"), "--collect-data", "tzdata",
        "--distpath", str(WORK / "portable"), "--workpath", str(WORK / "pyinstaller"),
        "--specpath", str(WORK), str(WINDOWS / "launch.py"))
    package_dir = WORK / "portable" / "KJ-Astrology"
    result = WORK / "portable-self-test.txt"
    result.unlink(missing_ok=True)
    run(str(package_dir / "KJ-Astrology.exe"), "--self-test", str(result), timeout=45)
    print(result.read_text(encoding="utf-8").strip())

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
    (sources / "UPSTREAM.txt").write_text(
        "The application snapshot and Swiss Ephemeris source are included here.\n"
        f"Unmodified Qt 6.8.3 module sources: {QT_SOURCE}\n"
        f"Unmodified PySide6 and Shiboken 6.8.3 binding source: {PYSIDE_SOURCE}\n"
        f"CPython {platform.python_version()} source: "
        f"https://www.python.org/ftp/python/{platform.python_version()}/\n"
        "See licenses/DEPENDENCIES.txt for other exact versions and their source pages.\n",
        encoding="utf-8",
    )

    notices = package_dir / "licenses"
    notices.mkdir(exist_ok=True)
    shutil.copy2(WINDOWS / "LGPL-3.txt", notices)
    shutil.copy2(WINDOWS / "GPL-3.txt", notices)
    shutil.copy2(Path(sys.base_prefix) / "LICENSE.txt", notices / "CPython-LICENSE.txt")
    copy_dependency_notices(notices)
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

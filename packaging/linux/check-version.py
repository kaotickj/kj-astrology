"""Reject reuse of a Debian package version when runtime/build inputs change."""
import re
import subprocess
import sys
import tomllib
from pathlib import Path

def git(*args):
    return subprocess.check_output(["git", *args])

def deb_version(version):
    return re.sub(r"\.dev([0-9]+)$", r"~dev\1", version)

def main(base):
    changed = git("diff", "--name-only", "-z", base, "HEAD").decode().split("\0")
    relevant = any(path == "pyproject.toml" or path.startswith("src/") or
        (path.startswith("packaging/linux/") and path not in {
            "packaging/linux/README.md", "packaging/linux/check-version.py"})
        for path in changed)
    if not relevant:
        print("No application or installer input changes; no version bump required.")
        return
    previous = tomllib.loads(git("show", f"{base}:pyproject.toml").decode())["project"]["version"]
    current = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    subprocess.run(["dpkg", "--validate-version", deb_version(current)], check=True)
    if subprocess.run(["dpkg", "--compare-versions", deb_version(current), "gt",
                       deb_version(previous)]).returncode:
        raise SystemExit(f"Package version must increase: {previous} -> {current}")
    print(f"Package version verified: {deb_version(previous)} -> {deb_version(current)}")

if __name__ == "__main__":
    main(sys.argv[1])

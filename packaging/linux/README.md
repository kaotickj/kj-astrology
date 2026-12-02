# Debian 13 installer (development preview)

Initial target: Debian 13 (trixie), amd64, system Python 3.13. Other Linux
distributions and CPU architectures are not certified by this workflow.
The package uses Debian's PySide6 and Matplotlib dependencies and includes a
locally built pyswisseph extension. The package does not bundle Qt or change
system Python via pip. APT needs access to the configured Debian repositories
if runtime dependencies are not installed. No network is needed by the app
for natal calculations after installation.

## Build artifact

Download and extract the Linux installer artifact from a successful GitHub
Actions **Linux installer** run. Verify integrity inside the extracted folder:

```sh
sha256sum -c SHA256SUMS
sudo apt install ./kj-astrology_0.1.0~dev1_amd64.deb
kj-astrology
```

APT upgrades an existing installation automatically when the downloaded package has a higher version. Verify the installed version with `dpkg-query -W kj-astrology`. Prefer artifacts from successful runs on the merged `main` branch.

The desktop launcher is also available in the application menu. For a
headless smoke check:

```sh
QT_QPA_PLATFORM=offscreen kj-astrology --self-test
```

Remove with `sudo apt remove kj-astrology`. The package does not delete user
files or automatically remove shared dependencies.

## Build from source

On a clean Debian 13 amd64 build environment:

```sh
sudo apt update
sudo apt install -y git build-essential python3-dev python3-venv python3-pip python3-setuptools python3-wheel desktop-file-utils
bash packaging/linux/build-deb.sh
```

Build from a clean committed checkout. The build script emits the package,
corresponding project source snapshot, exact pyswisseph source archive and
SHA-256 checksums. The source snapshot can be rebuilt by initializing a Git
repository and committing its extracted files, or by checking out the
original build commit. CI installs the package, runs tests against the
installed code, starts a headless Qt window, validates chart export, and
uninstalls it. Artifacts are development previews, not signed public releases.
Before public distribution, review the bundled dependency notices and
corresponding-source obligations per AGENTS.md.

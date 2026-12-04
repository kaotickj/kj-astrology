"""Portable launcher and packaged application smoke test."""
from datetime import datetime, timezone
from pathlib import Path
import ssl
import sys
from tempfile import TemporaryDirectory
import traceback
from zoneinfo import ZoneInfo


def self_test(result):
    from PySide6.QtCore import QLibraryInfo, QPluginLoader
    from PySide6.QtWidgets import QApplication
    from kj_astrology.app import Window
    from kj_astrology.calculation import calculate
    from kj_astrology.wheel import draw_wheel

    app = QApplication([])
    plugin_path = Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath))
    windows_platform = QPluginLoader(str(plugin_path / "platforms" / "qwindows.dll"))
    assert windows_platform.load(), windows_platform.errorString()
    window = Window()
    window.show()
    app.processEvents()
    moment = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    assert moment.astimezone(ZoneInfo("America/New_York")).hour == 7
    assert ssl.create_default_context().check_hostname
    chart = calculate("Windows portable smoke", moment, 40, -74)
    assert len(chart.planets) == 10 and len(chart.cusps) == 12
    assert 279 < chart.planets[0].longitude < 282
    draw_wheel(window.figure, chart)
    window.canvas.draw()
    with TemporaryDirectory() as directory:
        exported = Path(directory) / "chart.png"
        window.figure.savefig(exported)
        assert exported.stat().st_size > 1000
    window.close()
    result.write_text("Passed native startup, Swiss Ephemeris, time zone data, TLS initialization and chart export.\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        result = Path(sys.argv[2])
        try:
            self_test(result)
        except Exception:
            result.write_text(traceback.format_exc(), encoding="utf-8")
            sys.exit(1)
    else:
        from kj_astrology.app import main
        sys.exit(main())

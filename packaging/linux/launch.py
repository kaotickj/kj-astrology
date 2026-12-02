"""Installed launcher; keep bundled dependencies isolated from user PYTHONPATH."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        from datetime import datetime, timezone
        from tempfile import TemporaryDirectory
        from PySide6.QtWidgets import QApplication
        from kj_astrology.app import Window
        from kj_astrology.calculation import calculate
        from kj_astrology.wheel import draw_wheel
        app = QApplication([])
        window = Window()
        chart = calculate("Installation test", datetime(2000, 1, 1, 12,
                          tzinfo=timezone.utc), 40, -74)
        assert len(chart.planets) == 10 and len(chart.cusps) == 12
        draw_wheel(window.figure, chart)
        window.canvas.draw()
        with TemporaryDirectory() as temp:
            path = Path(temp) / "chart.png"
            window.figure.savefig(path)
            assert path.stat().st_size > 1000
        window.close()
        print("KJ Astrology installation smoke test passed.")
    else:
        from kj_astrology.app import main
        sys.exit(main())

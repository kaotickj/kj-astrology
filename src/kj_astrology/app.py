"""Single-window desktop natal chart prototype."""
from datetime import datetime, timezone
from pathlib import Path
import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QFormLayout, QLineEdit, QDoubleSpinBox, QComboBox, QPushButton, QTabWidget,
    QPlainTextEdit, QFileDialog, QMessageBox, QSplitter, QLabel, QDialog,
    QDateEdit, QTimeEdit, QInputDialog, QCompleter)
from PySide6.QtCore import Qt, QDate, QTime
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from .calculation import calculate, HOUSE_SYSTEMS, house_of
from .wheel import draw_wheel
from .interpretations import report
from .location_dialog import LocationDialog
from .birthtime import zone_names, birth_time_candidates, describe_candidate

class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KJ Astrology | Natal workspace")
        self.resize(1100, 760)
        self.chart = None
        root = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(root)
        sidebar = QWidget()
        form = QFormLayout(sidebar)
        self.name = QLineEdit()
        self.birth_date = QDateEdit(QDate(2000, 1, 1))
        self.birth_date.setDateRange(QDate(1800, 1, 1), QDate(2399, 12, 31))
        self.birth_date.setDisplayFormat("MMM d, yyyy")
        self.birth_date.setCalendarPopup(True)
        self.birth_date.setAccessibleName("Birth date")
        self.birth_time = QTimeEdit(QTime(12, 0))
        self.birth_time.setDisplayFormat("h:mm AP")
        self.birth_time.setAccessibleName("Local birth time")
        self.birth_zone = QComboBox()
        self.birth_zone.setEditable(True)
        self.birth_zone.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.birth_zone.addItems(zone_names())
        self.birth_zone.setCurrentIndex(-1)
        self.birth_zone.lineEdit().setPlaceholderText("Choose birthplace time zone")
        self.birth_zone.setAccessibleName("Birthplace time zone")
        self.birth_zone.setToolTip("Automatically selected by birthplace lookup; otherwise choose the historical location's IANA time zone.")
        self.birth_zone.completer().setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.birth_zone.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.birth_zone.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.lat = QDoubleSpinBox()
        self.lat.setRange(-89.9999,89.9999)
        self.lat.setDecimals(4)
        self.lon = QDoubleSpinBox()
        self.lon.setRange(-180,180)
        self.lon.setDecimals(4)
        self.house = QComboBox()
        self.house.addItems(HOUSE_SYSTEMS.keys())
        form.addRow("Name", self.name)
        form.addRow("Birth date", self.birth_date)
        form.addRow("Local birth time", self.birth_time)
        self.birthplace = QLabel("Manual coordinates")
        self.birthplace.setWordWrap(True)
        lookup = QPushButton("Find birthplace (online)")
        lookup.clicked.connect(self.lookup_birthplace)
        form.addRow("Place of birth", self.birthplace)
        form.addRow(lookup)
        form.addRow("Time zone", self.birth_zone)
        self.lat.valueChanged.connect(self.coordinates_edited)
        self.lon.valueChanged.connect(self.coordinates_edited)
        form.addRow("Latitude (north +)", self.lat)
        form.addRow("Longitude (east +)", self.lon)
        form.addRow("House system", self.house)
        calculate_button = QPushButton("Calculate natal chart")
        calculate_button.clicked.connect(self.refresh)
        form.addRow(calculate_button)
        export_button = QPushButton("Export chart")
        export_button.clicked.connect(self.export_chart)
        form.addRow(export_button)
        root.addWidget(sidebar)
        tabs = QTabWidget()
        root.addWidget(tabs)
        wheel = QWidget()
        layout = QVBoxLayout(wheel)
        self.figure = Figure(figsize=(7,7),layout="constrained")
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout.addWidget(NavigationToolbar2QT(self.canvas,self))
        layout.addWidget(self.canvas)
        tabs.addTab(wheel,"Chart wheel")
        self.data = QPlainTextEdit()
        self.data.setReadOnly(True)
        tabs.addTab(self.data,"Positions and aspects")
        self.reading = QPlainTextEdit()
        self.reading.setReadOnly(True)
        tabs.addTab(self.reading,"Historical interpretations")
        root.setStretchFactor(1,1)
        self.statusBar().showMessage("Enter birth details; default values are an example only.")

    def coordinates_edited(self, _value):
        if self.birthplace.text() != "Manual coordinates":
            self.birth_zone.setCurrentIndex(-1)
            self.birth_zone.clearEditText()
        self.birthplace.setText("Manual coordinates")
        self.birthplace.setToolTip("")

    def lookup_birthplace(self):
        dialog = LocationDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.selected_place:
            place = dialog.selected_place
            self.lat.setValue(place.latitude)
            self.lon.setValue(place.longitude)
            self.birthplace.setTextFormat(Qt.TextFormat.PlainText)
            self.birthplace.setText(place.label)
            self.birthplace.setToolTip(
                f"Location: GeoNames via Open-Meteo (CC BY 4.0). "
                f"Time zone: {place.timezone or 'unavailable'}.")
            index = self.birth_zone.findText(place.timezone)
            self.birth_zone.setCurrentIndex(index)
            if index < 0:
                self.birth_zone.clearEditText()
                self.statusBar().showMessage("Birthplace selected; choose its time zone manually.")
            else:
                self.statusBar().showMessage("Birthplace and time zone selected. Enter the local birth time.")

    def resolve_birth_time(self):
        date = self.birth_date.date()
        clock = self.birth_time.time()
        local = datetime(date.year(), date.month(), date.day(),
                         clock.hour(), clock.minute())
        candidates = birth_time_candidates(local, self.birth_zone.currentText())
        if not candidates:
            raise ValueError("This local time did not exist because the clocks moved forward. Check the recorded birth time and time zone.")
        if len(candidates) == 1:
            return candidates[0]
        choices = [describe_candidate(candidate) for candidate in candidates]
        choice, accepted = QInputDialog.getItem(
            self, "Repeated local birth time",
            "Clocks moved backward on this date. Select the recorded occurrence or cancel:",
            choices, 0, False)
        return candidates[choices.index(choice)] if accepted else None

    def refresh(self):
        try:
            instant = self.resolve_birth_time()
            if instant is None:
                return
            chart = calculate(self.name.text(), instant, self.lat.value(),
                              self.lon.value(), self.house.currentText())
            draw_wheel(self.figure,chart)
            self.canvas.draw()
            lines = [f"Local birth: {instant:%b %d, %Y %I:%M %p} ({instant.tzinfo.key})",
                     f"Resolved time: {describe_candidate(instant)}",
                     f"UTC: {chart.utc.isoformat()}",
                     f"Tropical / Moshier / {chart.system}",
                     f"Coordinates: {chart.latitude:.4f}, {chart.longitude:.4f}",
                     f"ASC {chart.ascendant:.3f}° | MC {chart.mc:.3f}°",""]
            for p in chart.planets:
                lines.append(f"{p.name:10} {p.display} | House {house_of(p.longitude, chart.cusps)}"
                             + (" | R" if p.speed < 0 else ""))
            lines += ["", "House cusps:"] + [f"{i+1}: {c:.3f}°" for i,c in enumerate(chart.cusps)]
            lines += ["", "Major aspects:"] + [
                f"{a.first} {a.kind} {a.second} (orb {a.orb:.2f}°)" for a in chart.aspects]
            self.data.setPlainText("\n".join(lines))
            self.reading.setPlainText(report(chart))
            self.chart = chart
            self.statusBar().showMessage("Natal chart calculated (Moshier; tropical zodiac).")
        except Exception as exc:
            self.chart = None
            self.figure.clear()
            self.canvas.draw_idle()
            self.data.clear()
            self.reading.clear()
            QMessageBox.warning(self,"Chart calculation",str(exc))

    def export_chart(self):
        if self.chart is None:
            QMessageBox.information(self,"Export","Calculate a chart first.")
            return
        path, selected = QFileDialog.getSaveFileName(self,"Export chart","natal-chart.png",
            "PNG image (*.png);;SVG vector (*.svg);;PDF document (*.pdf)")
        if path:
            extension = {"PNG image (*.png)":".png","SVG vector (*.svg)":".svg",
                         "PDF document (*.pdf)":".pdf"}[selected]
            if Path(path).suffix.lower() != extension:
                path += extension
            try:
                self.figure.savefig(path,dpi=200)
            except Exception as exc:
                QMessageBox.warning(self,"Export failed",str(exc))

def main():
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())

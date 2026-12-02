"""Responsive, explicitly initiated online birthplace search dialog."""
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QLabel, QListWidget, QListWidgetItem, QDialogButtonBox)
from .locations import search_places

class LookupSignals(QObject):
    completed = Signal(object, str)

class LookupJob(QRunnable):
    def __init__(self, query):
        super().__init__()
        self.query = query
        self.signals = LookupSignals()

    def run(self):
        try:
            places = search_places(self.query)
        except Exception:
            self.signals.completed.emit((), "Lookup failed. Check your internet connection or enter coordinates manually.")
        else:
            self.signals.completed.emit(places, "")

class LocationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find place of birth")
        self.resize(650, 440)
        self.selected_place = None
        self.job = None
        layout = QVBoxLayout(self)
        privacy = QLabel("Online lookup sends only the entered place or postal code to Open-Meteo. "
                         "Your name and birth date/time are not sent.")
        privacy.setWordWrap(True)
        layout.addWidget(privacy)
        row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("City, state or country; or postal code")
        self.query.setMaxLength(150)
        self.query.setAccessibleName("Birthplace search")
        self.search = QPushButton("Search")
        self.search.setAutoDefault(False)
        self.search.clicked.connect(self.start_search)
        self.query.returnPressed.connect(self.start_search)
        row.addWidget(self.query)
        row.addWidget(self.search)
        layout.addLayout(row)
        self.results = QListWidget()
        self.results.setAccessibleName("Matching birthplaces")
        self.results.currentItemChanged.connect(self.selection_changed)
        self.results.itemDoubleClicked.connect(lambda _: self.accept_selected())
        layout.addWidget(self.results)
        self.status = QLabel("Enter a city or postal code to begin.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        credits = QLabel('Location data: <a href="https://www.geonames.org/">GeoNames</a> via '
                         '<a href="https://open-meteo.com/en/docs/geocoding-api">Open-Meteo</a> '
                         '(<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).')
        credits.setOpenExternalLinks(True)
        credits.setWordWrap(True)
        layout.addWidget(credits)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        self.use = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.use.setText("Use selected birthplace")
        self.use.setEnabled(False)
        self.use.setAutoDefault(False)
        buttons.accepted.connect(self.accept_selected)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def start_search(self):
        if self.job is not None:
            return
        query = self.query.text().strip()
        if len(query) < 2:
            self.status.setText("Enter at least two characters.")
            return
        self.results.clear()
        self.use.setEnabled(False)
        self.search.setEnabled(False)
        self.status.setText("Searching locations…")
        self.job = LookupJob(query)
        self.job.signals.completed.connect(self.show_results)
        QThreadPool.globalInstance().start(self.job)

    def show_results(self, places, error):
        self.job = None
        self.search.setEnabled(True)
        self.results.clear()
        for place in places:
            text = f"{place.label}  |  {place.latitude:.4f}, {place.longitude:.4f}"
            if place.timezone:
                text += f"  |  {place.timezone}"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, place)
            self.results.addItem(item)
        self.status.setText(error or (f"{len(places)} matches. Select the correct birthplace."
            if places else "No matching places. Try another spelling or enter coordinates manually."))

    def selection_changed(self, current, previous):
        self.use.setEnabled(current is not None and self.job is None)

    def accept_selected(self):
        item = self.results.currentItem()
        if item is not None and self.job is None:
            self.selected_place = item.data(Qt.ItemDataRole.UserRole)
            self.accept()

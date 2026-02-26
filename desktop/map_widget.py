import os
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtCore import QUrl, QTimer

class MapWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.web_view = QWebEngineView()
        
        # Allow local HTML file to access remote Tile JS CDNs
        self.web_view.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
        self.web_view.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
        self.web_view.settings().setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        
        self.layout.addWidget(self.web_view)
        
        # We serve a local static HTML file containing pure Leaflet JS
        self.map_file = os.path.abspath("map_static.html")
        self.web_view.setUrl(QUrl.fromLocalFile(self.map_file))

        self.current_lat = 0
        self.current_lon = 0
        self.current_hdg = 0
        self.map_loaded = False
        self.pending_update = False
        
        self.web_view.loadFinished.connect(self._on_load_finished)

        # Timer to throttle JS updates to 5Hz to prevent UI choke
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self._apply_js_update)
        self.update_timer.start(200)

    def _on_load_finished(self, ok):
        if ok:
            self.map_loaded = True

    def update_telemetry(self, telemetry):
        msg_type = telemetry.get('type')
        data = telemetry.get('data')

        if msg_type == 'GLOBAL_POSITION_INT':
            lat = data.get('lat', 0) / 1e7
            lon = data.get('lon', 0) / 1e7
            hdg = data.get('hdg', 0) / 100.0

            if lat != 0 and lon != 0:
                self.current_lat = lat
                self.current_lon = lon
                self.current_hdg = hdg
                self.pending_update = True

    def _apply_js_update(self):
        if self.map_loaded and self.pending_update:
            # We call the globally exposed function in our static HTML map
            js = f"window.updateDronePosition({self.current_lat}, {self.current_lon}, {self.current_hdg});"
            self.web_view.page().runJavaScript(js)
            self.pending_update = False

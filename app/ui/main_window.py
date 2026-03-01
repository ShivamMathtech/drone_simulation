from PyQt6 import QtCore, QtWidgets
from PyQt6.QtWebEngineWidgets import QWebEngineView

from app.core.simulation import SimulationEngine
from app.ui.panels import ControlButton, PanelWidget, StatRow


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, engine: SimulationEngine) -> None:
        super().__init__()
        self.engine = engine
        self.setWindowTitle("Drone Tactical Simulator")
        self.resize(1400, 860)
        self.setStyleSheet("QMainWindow { background-color: #0b0f14; }")
        root = QtWidgets.QWidget()
        self.setCentralWidget(root)
        main_layout = QtWidgets.QVBoxLayout(root)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        self.top_bar = self._build_top_bar()
        main_layout.addWidget(self.top_bar)

        middle_layout = QtWidgets.QHBoxLayout()
        middle_layout.setSpacing(10)
        self.live_panel = self._build_live_panel()
        self.map_panel = self._build_map_panel()
        self.alerts_panel = self._build_alerts_panel()
        middle_layout.addWidget(self.live_panel, 3)
        middle_layout.addWidget(self.map_panel, 5)
        middle_layout.addWidget(self.alerts_panel, 2)
        main_layout.addLayout(middle_layout, 6)

        bottom_layout = QtWidgets.QHBoxLayout()
        bottom_layout.setSpacing(10)
        self.telemetry_panel = self._build_telemetry_panel()
        self.control_panel = self._build_control_panel()
        self.log_panel = self._build_log_panel()
        bottom_layout.addWidget(self.telemetry_panel, 3)
        bottom_layout.addWidget(self.control_panel, 3)
        bottom_layout.addWidget(self.log_panel, 4)
        main_layout.addLayout(bottom_layout, 3)

        self.refresh_timer = QtCore.QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_ui)
        self.refresh_timer.start(self.engine.settings.ui_refresh_ms)

    def _build_top_bar(self) -> QtWidgets.QWidget:
        bar = QtWidgets.QFrame()
        bar.setStyleSheet("QFrame { background-color: #111827; color: #e5e7eb; }")
        layout = QtWidgets.QHBoxLayout(bar)
        layout.setContentsMargins(12, 8, 12, 8)
        self.drone_id_label = QtWidgets.QLabel("Drone: --")
        self.mode_label = QtWidgets.QLabel("Mode: --")
        self.signal_label = QtWidgets.QLabel("Signal: --")
        self.battery_label = QtWidgets.QLabel("Battery: --")
        self.timer_label = QtWidgets.QLabel("Mission: --")
        layout.addWidget(self.drone_id_label)
        layout.addStretch()
        layout.addWidget(self.mode_label)
        layout.addStretch()
        layout.addWidget(self.signal_label)
        layout.addStretch()
        layout.addWidget(self.battery_label)
        layout.addStretch()
        layout.addWidget(self.timer_label)
        return bar

    def _build_live_panel(self) -> PanelWidget:
        panel = PanelWidget("Live Feed")
        layout = QtWidgets.QVBoxLayout(panel.body)
        self.live_feed_label = QtWidgets.QLabel("Video Feed Placeholder")
        self.live_feed_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.live_feed_label.setStyleSheet("QLabel { background-color: #1f2937; padding: 20px; }")
        layout.addWidget(self.live_feed_label, 1)
        toggles = QtWidgets.QHBoxLayout()
        self.thermal_button = ControlButton("Thermal")
        self.snapshot_button = ControlButton("Snapshot")
        self.record_button = ControlButton("Record")
        toggles.addWidget(self.thermal_button)
        toggles.addWidget(self.snapshot_button)
        toggles.addWidget(self.record_button)
        layout.addLayout(toggles)
        return panel

    def _build_map_panel(self) -> PanelWidget:
        panel = PanelWidget("Tactical Map")
        layout = QtWidgets.QVBoxLayout(panel.body)
        self.map_view = QWebEngineView()
        self.map_view.setHtml(
            """
            <!DOCTYPE html>
            <html lang="en">
              <head>
                <meta charset="utf-8" />
                <meta name="viewport" content="width=device-width, initial-scale=1.0" />
                <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                <style>
                  html, body, #map {
                    margin: 0;
                    height: 100%;
                    width: 100%;
                    background: #0f172a;
                  }
                </style>
              </head>
              <body>
                <div id="map"></div>
                <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                <script>
                  const map = L.map("map").setView([37.7749, -122.4194], 12);
                  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                    maxZoom: 19,
                    attribution: '&copy; OpenStreetMap contributors'
                  }).addTo(map);
                  const drone = L.marker([37.7749, -122.4194]).addTo(map);
                  const route = L.polyline([
                    [37.7749, -122.4194],
                    [37.7849, -122.4094],
                    [37.7949, -122.4294]
                  ], { color: "#38bdf8" }).addTo(map);
                  map.fitBounds(route.getBounds());
                </script>
              </body>
            </html>
            """
        )
        layout.addWidget(self.map_view)
        return panel

    def _build_alerts_panel(self) -> PanelWidget:
        panel = PanelWidget("AI Alerts")
        layout = QtWidgets.QVBoxLayout(panel.body)
        self.alert_list = QtWidgets.QListWidget()
        self.alert_list.setStyleSheet("QListWidget { background-color: #0f172a; }")
        layout.addWidget(self.alert_list)
        return panel

    def _build_telemetry_panel(self) -> PanelWidget:
        panel = PanelWidget("Telemetry")
        layout = QtWidgets.QVBoxLayout(panel.body)
        self.telemetry_rows = {
            "Altitude": StatRow("Altitude"),
            "Speed": StatRow("Speed"),
            "Pitch": StatRow("Pitch"),
            "Roll": StatRow("Roll"),
            "Yaw": StatRow("Yaw"),
            "Voltage": StatRow("Voltage"),
            "Wind": StatRow("Wind"),
            "Signal": StatRow("Signal"),
        }
        for row in self.telemetry_rows.values():
            layout.addWidget(row)
        layout.addStretch()
        return panel

    def _build_control_panel(self) -> PanelWidget:
        panel = PanelWidget("Controls")
        layout = QtWidgets.QVBoxLayout(panel.body)
        grid = QtWidgets.QGridLayout()
        self.arm_button = ControlButton("Arm")
        self.takeoff_button = ControlButton("Takeoff")
        self.land_button = ControlButton("Land")
        self.rtl_button = ControlButton("Return")
        self.emergency_button = ControlButton("Emergency")
        self.patrol_button = ControlButton("Auto Patrol")
        self.record_toggle = ControlButton("Start Recording")
        grid.addWidget(self.arm_button, 0, 0)
        grid.addWidget(self.takeoff_button, 0, 1)
        grid.addWidget(self.land_button, 1, 0)
        grid.addWidget(self.rtl_button, 1, 1)
        grid.addWidget(self.emergency_button, 2, 0)
        grid.addWidget(self.patrol_button, 2, 1)
        grid.addWidget(self.record_toggle, 3, 0, 1, 2)
        layout.addLayout(grid)
        layout.addStretch()
        self.arm_button.clicked.connect(self.engine.arm)
        self.takeoff_button.clicked.connect(self.engine.takeoff)
        self.land_button.clicked.connect(self.engine.land)
        self.rtl_button.clicked.connect(self.engine.return_to_base)
        self.emergency_button.clicked.connect(self.engine.emergency_stop)
        self.record_toggle.clicked.connect(self.engine.start_recording)
        return panel

    def _build_log_panel(self) -> PanelWidget:
        panel = PanelWidget("Mission Log")
        layout = QtWidgets.QVBoxLayout(panel.body)
        self.log_list = QtWidgets.QListWidget()
        self.log_list.setStyleSheet("QListWidget { background-color: #0f172a; }")
        layout.addWidget(self.log_list)
        return panel

    def _refresh_ui(self) -> None:
        snapshot = self.engine.snapshot()
        telemetry = snapshot.telemetry
        self.drone_id_label.setText(f"Drone: {self.engine.settings.drone_id}")
        self.mode_label.setText(f"Mode: {telemetry.state.mode}")
        self.signal_label.setText(f"Signal: {telemetry.state.signal * 100:.0f}%")
        self.battery_label.setText(f"Battery: {telemetry.state.battery:.0f}%")
        self.timer_label.setText(f"Mission: {telemetry.state.timestamp:.1f}s")
        self.telemetry_rows["Altitude"].value.setText(f"{telemetry.altitude:.1f} m")
        self.telemetry_rows["Speed"].value.setText(f"{telemetry.speed:.1f} m/s")
        self.telemetry_rows["Pitch"].value.setText(f"{telemetry.pitch:.2f}")
        self.telemetry_rows["Roll"].value.setText(f"{telemetry.roll:.2f}")
        self.telemetry_rows["Yaw"].value.setText(f"{telemetry.yaw:.2f}")
        self.telemetry_rows["Voltage"].value.setText(f"{telemetry.voltage:.2f} V")
        self.telemetry_rows["Wind"].value.setText(f"{telemetry.wind_speed:.1f} m/s")
        self.telemetry_rows["Signal"].value.setText(f"{telemetry.state.signal * 100:.0f}%")
        for alert in snapshot.alerts[-3:]:
            self.alert_list.insertItem(0, f"{alert.kind} {alert.confidence:.2f}")
        if self.engine.logger.events:
            timestamp, message = self.engine.logger.events[-1]
            self.log_list.insertItem(0, f"{timestamp:.0f} {message}")

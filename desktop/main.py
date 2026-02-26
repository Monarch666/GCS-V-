import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                               QVBoxLayout, QPushButton, QLabel)
from PySide6.QtCore import Qt, QTimer
from mavlink_thread import MavlinkThread
from hud_widget import HUDWidget
from map_widget import MapWidget

class GCSWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ground Control Station (Qt)")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow { background-color: #0f0f15; }
            QLabel { color: white; font-family: 'Segoe UI', sans-serif; }
            QPushButton {
                background-color: rgba(255, 255, 255, 10);
                color: white;
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 8px;
                padding: 10px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 20); }
            QPushButton:pressed { background-color: rgba(255, 255, 255, 30); }
            .arm-btn { background-color: rgba(239, 68, 68, 40); color: #fca5a5; border-color: rgba(239, 68, 68, 100); }
            .arm-btn:hover { background-color: rgba(239, 68, 68, 80); }
            .disarm-btn { background-color: rgba(234, 179, 8, 40); color: #fde047; border-color: rgba(234, 179, 8, 100); }
            .disarm-btn:hover { background-color: rgba(234, 179, 8, 80); }
        """)

        # Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # Left Column (HUD & Controls)
        left_column = QVBoxLayout()
        left_column.setSpacing(15)
        
        # Connection Status
        self.status_lbl = QLabel("DISCONNECTED")
        self.status_lbl.setStyleSheet("color: #fca5a5; font-weight: bold; background: rgba(239, 68, 68, 20); padding: 5px 15px; border-radius: 10px;")
        self.status_lbl.setAlignment(Qt.AlignCenter)
        left_column.addWidget(self.status_lbl)

        # HUD
        self.hud = HUDWidget()
        left_column.addWidget(self.hud)

        # Controls
        controls = QWidget()
        controls.setObjectName("controlsPanel")
        controls.setStyleSheet("#controlsPanel { background-color: rgba(25, 25, 35, 200); border: 1px solid rgba(255, 255, 255, 30); border-radius: 10px; }")
        ctrl_layout = QVBoxLayout(controls)
        
        lbl_ctrl = QLabel("CONTROLS")
        lbl_ctrl.setStyleSheet("color: #4f46e5; font-weight: bold;")
        ctrl_layout.addWidget(lbl_ctrl)

        btn_layout = QHBoxLayout()
        self.btn_arm = QPushButton("ARM")
        self.btn_arm.setProperty("class", "arm-btn")
        self.btn_disarm = QPushButton("DISARM")
        self.btn_disarm.setProperty("class", "disarm-btn")
        
        btn_layout.addWidget(self.btn_arm)
        btn_layout.addWidget(self.btn_disarm)
        ctrl_layout.addLayout(btn_layout)

        # Modes
        mode_layout = QHBoxLayout()
        self.btn_guided = QPushButton("GUIDED")
        self.btn_auto = QPushButton("AUTO")
        self.btn_rtl = QPushButton("RTL")
        self.btn_loiter = QPushButton("LOITER")
        
        mode_layout.addWidget(self.btn_guided)
        mode_layout.addWidget(self.btn_auto)
        mode_layout.addWidget(self.btn_rtl)
        mode_layout.addWidget(self.btn_loiter)
        ctrl_layout.addLayout(mode_layout)

        left_column.addWidget(controls)
        left_column.addStretch()

        main_layout.addLayout(left_column, 1)

        # Right Column (Map)
        self.map_widget = MapWidget()
        main_layout.addWidget(self.map_widget, 3)

        # MAVLink Thread
        self.mavlink = MavlinkThread("com5")
        self.mavlink.connection_status.connect(self.update_connection_status)
        self.mavlink.telemetry_update.connect(self.process_telemetry)
        
        # Connect Buttons
        self.btn_arm.clicked.connect(lambda: self.mavlink.send_command("arm"))
        self.btn_disarm.clicked.connect(lambda: self.mavlink.send_command("disarm"))
        self.btn_guided.clicked.connect(lambda: self.mavlink.send_command("set_mode", {"mode": "GUIDED"}))
        self.btn_auto.clicked.connect(lambda: self.mavlink.send_command("set_mode", {"mode": "AUTO"}))
        self.btn_rtl.clicked.connect(lambda: self.mavlink.send_command("set_mode", {"mode": "RTL"}))
        self.btn_loiter.clicked.connect(lambda: self.mavlink.send_command("set_mode", {"mode": "LOITER"}))

        # Start MAVLink
        self.mavlink.start()

    def update_connection_status(self, connected):
        if connected:
            self.status_lbl.setText("CONNECTED")
            self.status_lbl.setStyleSheet("color: #86efac; font-weight: bold; background: rgba(34, 197, 94, 20); padding: 5px 15px; border-radius: 10px;")
        else:
            self.status_lbl.setText("DISCONNECTED")
            self.status_lbl.setStyleSheet("color: #fca5a5; font-weight: bold; background: rgba(239, 68, 68, 20); padding: 5px 15px; border-radius: 10px;")

    def process_telemetry(self, telemetry):
        # Dispatch telemetry to the display widgets
        self.hud.update_telemetry(telemetry)
        self.map_widget.update_telemetry(telemetry)

    def closeEvent(self, event):
        self.mavlink.stop()
        self.mavlink.wait()
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GCSWindow()
    window.show()
    sys.exit(app.exec())

import math
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtGui import QPainter, QColor, QBrush, QPen, QFont
from PySide6.QtCore import Qt, QRectF

class AttitudeIndicator(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(250, 250)
        self.roll = 0.0 # radians
        self.pitch = 0.0 # radians

    def update_attitude(self, roll, pitch):
        self.roll = roll
        self.pitch = pitch
        self.update() # trigger paintEvent

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        cx = width / 2
        cy = height / 2

        # Draw sky background
        painter.fillRect(0, 0, width, height, QColor(41, 128, 185))

        # Save state before rotation/translation
        painter.save()
        
        # Translate to center
        painter.translate(cx, cy)
        
        # Rotate by roll
        painter.rotate(-math.degrees(self.roll))
        
        # Translate by pitch
        pitch_pixels = self.pitch * (height / 2.0)
        painter.translate(0, pitch_pixels)

        # Draw ground
        ground_rect = QRectF(-width*2, 0, width*4, height*4)
        painter.fillRect(ground_rect, QColor(139, 69, 19))
        
        # Draw horizon line
        painter.setPen(QPen(QColor(46, 204, 113), 3))
        painter.drawLine(-width*2, 0, width*2, 0)

        # Restore state
        painter.restore()

        # Draw fixed aircraft reticle
        painter.translate(cx, cy)
        painter.setPen(QPen(QColor(231, 76, 60), 4))
        painter.drawLine(-40, 0, -10, 0)
        painter.drawLine(10, 0, 40, 0)
        painter.drawPoint(0, 0)

class CompassWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(250, 50)
        self.heading = 0.0 # degrees

    def update_heading(self, heading):
        self.heading = heading
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # Background
        painter.fillRect(0, 0, width, height, QColor(25, 25, 35))
        
        # Center marker (Reticle)
        painter.setPen(QPen(QColor(231, 76, 60), 3))
        painter.drawLine(width/2, 0, width/2, height)
        
        painter.setPen(QPen(QColor(255, 255, 255), 1))
        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)
        
        # Draw compass degrees based on current heading
        # Show 90 degrees total (45 left, 45 right)
        px_per_deg = width / 90.0
        
        for i in range(-45, 46):
            deg = (int(self.heading) + i) % 360
            if deg < 0: deg += 360
            
            x = (width / 2) + (i * px_per_deg)
            
            # Major ticks every 15 degrees
            if deg % 15 == 0:
                painter.drawLine(x, 0, x, 15)
                # Labels for Cardinal directions and 30 deg marks
                if deg == 0: text = "N"
                elif deg == 90: text = "E"
                elif deg == 180: text = "S"
                elif deg == 270: text = "W"
                elif deg % 30 == 0: text = str(deg)
                else: text = ""
                
                if text:
                    font.setBold(text in ["N", "E", "S", "W"])
                    if text in ["N", "E", "S", "W"]:
                        painter.setPen(QPen(QColor(79, 70, 229), 2)) # Indigo for cardinal
                    else:
                        painter.setPen(QPen(QColor(200, 200, 200), 1))
                        
                    painter.setFont(font)
                    metrics = painter.fontMetrics()
                    tw = metrics.horizontalAdvance(text)
                    painter.drawText(x - tw/2, 30, text)
                    painter.setPen(QPen(QColor(255, 255, 255), 1)) # reset
            elif deg % 5 == 0: # Minor ticks every 5 degrees
                painter.drawLine(x, 0, x, 8)

class HUDWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("hudPanel")
        self.setStyleSheet("""
            #hudPanel {
                background-color: rgba(25, 25, 35, 200);
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 10px;
            }
            QLabel { color: white; font-family: 'Courier New', monospace; }
            .title { color: #4f46e5; font-weight: bold; font-family: 'Segoe UI', sans-serif; }
            .value { font-size: 24px; font-weight: bold; }
            .label { color: #aaa; font-size: 10px; font-family: 'Segoe UI', sans-serif; letter-spacing: 1px; }
        """)

        layout = QVBoxLayout(self)
        
        title = QLabel("FLIGHT HUD")
        title.setProperty("class", "title")
        layout.addWidget(title)

        # Data Grid
        grid_layout = QHBoxLayout()
        
        # Alt
        alt_layout = QVBoxLayout()
        lbl_alt = QLabel("ALTITUDE (m)")
        lbl_alt.setProperty("class", "label")
        self.val_alt = QLabel("0.0")
        self.val_alt.setProperty("class", "value")
        self.val_alt.setStyleSheet("color: #60a5fa;")
        alt_layout.addWidget(lbl_alt)
        alt_layout.addWidget(self.val_alt)
        grid_layout.addLayout(alt_layout)

        # Spd
        spd_layout = QVBoxLayout()
        lbl_spd = QLabel("GROUND SPD")
        lbl_spd.setProperty("class", "label")
        self.val_spd = QLabel("0.0")
        self.val_spd.setProperty("class", "value")
        self.val_spd.setStyleSheet("color: #34d399;")
        spd_layout.addWidget(lbl_spd)
        spd_layout.addWidget(self.val_spd)
        grid_layout.addLayout(spd_layout)

        # Hdg
        hdg_layout = QVBoxLayout()
        lbl_hdg = QLabel("HEADING")
        lbl_hdg.setProperty("class", "label")
        self.val_hdg = QLabel("0°")
        self.val_hdg.setProperty("class", "value")
        self.val_hdg.setStyleSheet("color: #fbbf24;")
        hdg_layout.addWidget(lbl_hdg)
        hdg_layout.addWidget(self.val_hdg)
        grid_layout.addLayout(hdg_layout)

        layout.addLayout(grid_layout)

        # Attitude Indicator
        self.attitude = AttitudeIndicator()
        layout.addWidget(self.attitude)

        # Compass Widget
        self.compass = CompassWidget()
        layout.addWidget(self.compass)

    def update_telemetry(self, telemetry):
        msg_type = telemetry.get('type')
        data = telemetry.get('data')

        if msg_type == 'ATTITUDE':
            roll = data.get('roll', 0)
            pitch = data.get('pitch', 0)
            self.attitude.update_attitude(roll, pitch)
            
            yaw = data.get('yaw', 0)
            deg = math.degrees(yaw)
            if deg < 0:
                deg += 360
            self.val_hdg.setText(f"{deg:.0f}°")
            self.compass.update_heading(deg)

        elif msg_type == 'GLOBAL_POSITION_INT':
            alt = data.get('relative_alt', 0) / 1000.0
            vx = data.get('vx', 0) / 100.0
            vy = data.get('vy', 0) / 100.0
            spd = math.sqrt(vx*vx + vy*vy)
            
            self.val_alt.setText(f"{alt:.1f}")
            self.val_spd.setText(f"{spd:.1f}")

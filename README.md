# GCS-V Ground Control Station

A modular Ground Control Station system incorporating a Python MAVLink telemetry backend, real-time vehicle dispatch pipeline, and Qt/desktop frontend interface.

Developed by **Aadarsh Sinha** ([@Monarch666](https://github.com/Monarch666)).

---

## 🛰️ Architecture

- `backend/`: FastAPI and PyMAVLink handler managing serial/UDP communication with flight controllers (ArduPilot/PX4).
- `desktop/`: Desktop user interface and telemetry monitor.
- `qgroundcontrol/`: Custom mission parameter profiles and layout configs.

---

## 🚀 Setup & Execution

### 1. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Run Telemetry Server
```bash
python main.py
```

### 3. Launch Simulated Drone Telemetry (Optional)
```bash
python dummy_drone.py
```

---

## 📄 License
MIT License © 2024 [Aadarsh Sinha](https://github.com/Monarch666).

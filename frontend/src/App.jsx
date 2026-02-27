import React, { useState, useEffect, useCallback } from 'react';
import MapComponent from './components/Map';
import HUDComponent from './components/HUD';
import ControlsComponent from './components/Controls';
import { Settings, Wifi, WifiOff, Battery, BatteryWarning } from 'lucide-react';

function App() {
  const [telemetry, setTelemetry] = useState({
    roll: 0, pitch: 0, yaw: 0,
    alt: 0, relative_alt: 0,
    vx: 0, vy: 0, vz: 0,
    heading: 0,
    lat: 0, lon: 0,
    battery_voltage: 0, battery_current: 0, battery_remaining: 0,
    armed: false, mode: 'UNKNOWN',
    gps_fix: 0, satellites_visible: 0
  });
  const [connected, setConnected] = useState(false);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    let reconnectTimeout = null;
    let socket = null;

    const connect = () => {
      socket = new WebSocket('ws://localhost:8000/ws');

      socket.onopen = () => {
        console.log('Connected to GCS backend');
        setConnected(true);
        setWs(socket);
      };

      socket.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === 'ATTITUDE') {
            setTelemetry(t => ({
              ...t,
              roll: msg.data.roll,
              pitch: msg.data.pitch,
              yaw: msg.data.yaw
            }));
          } else if (msg.type === 'GLOBAL_POSITION_INT') {
            setTelemetry(t => ({
              ...t,
              lat: msg.data.lat / 1e7,
              lon: msg.data.lon / 1e7,
              alt: msg.data.alt / 1000,
              relative_alt: msg.data.relative_alt / 1000,
              vx: msg.data.vx / 100,
              vy: msg.data.vy / 100,
              vz: msg.data.vz / 100,
              heading: msg.data.hdg / 100
            }));
          } else if (msg.type === 'HEARTBEAT') {
            const armed = (msg.data.base_mode & 128) !== 0;
            // Best effort mode mapping for arducopter
            const custom_mode = msg.data.custom_mode;
            const modeMap = { 0: 'STABILIZE', 3: 'AUTO', 4: 'GUIDED', 5: 'LOITER', 6: 'RTL', 9: 'LAND' };
            setTelemetry(t => ({
              ...t,
              armed,
              mode: modeMap[custom_mode] || `MODE_${custom_mode}`
            }));
          } else if (msg.type === 'SYS_STATUS') {
            setTelemetry(t => ({
              ...t,
              battery_voltage: msg.data.voltage_battery / 1000,
              battery_current: msg.data.current_battery / 100,
              battery_remaining: msg.data.battery_remaining
            }));
          } else if (msg.type === 'GPS_RAW_INT') {
            setTelemetry(t => ({
              ...t,
              gps_fix: msg.data.fix_type,
              satellites_visible: msg.data.satellites_visible
            }));
          }
        } catch (e) { /* ignore parse error */ }
      };

      socket.onclose = () => {
        console.log('Disconnected from GCS backend');
        setConnected(false);
        setWs(null);
        // Attempt reconnect in 2s
        reconnectTimeout = setTimeout(connect, 2000);
      };
    };

    connect();

    return () => {
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      if (socket) socket.close();
    };
  }, []);

  const sendCommand = useCallback((commandStr) => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(commandStr));
    }
  }, [ws]);

  return (
    <div className="w-screen h-screen flex flex-col relative bg-[#0f0f15] text-white overflow-hidden">
      {/* Background Map covers essentially everything */}
      <div className="absolute inset-0 z-0">
        <MapComponent telemetry={telemetry} />
      </div>

      {/* Top Bar - Glassmorphism */}
      <div className="z-10 absolute top-0 left-0 right-0 h-16 glass-panel m-4 flex items-center justify-between px-6">
        <div className="flex items-center space-x-4">
          <div className="font-bold text-xl tracking-wider text-indigo-400">GROUND CONTROL</div>
          <div className="h-6 w-px bg-white/20 mx-2"></div>
          <div className={`flex items-center space-x-2 px-3 py-1.5 rounded-full text-sm font-semibold transition-colors duration-300 ${connected ? 'bg-green-500/20 text-green-400 border border-green-500/30' : 'bg-red-500/20 text-red-400 border border-red-500/30'}`}>
            {connected ? <Wifi size={16} /> : <WifiOff size={16} />}
            <span>{connected ? 'CONNECTED' : 'DISCONNECTED'}</span>
          </div>
        </div>

        <div className="flex items-center space-x-6">
          <div className="flex space-x-4 text-sm font-mono glass-panel px-4 py-2 border-0">
            <div className="flex items-center space-x-3">
              {telemetry.battery_remaining < 20 ? <BatteryWarning size={20} className="text-red-400" /> : <Battery size={20} className="text-green-400" />}
              <div className="flex flex-col">
                <span className="text-gray-400 text-[10px] leading-tight">BATTERY</span>
                <span className={`text-sm tracking-wide ${telemetry.battery_remaining < 20 ? 'text-red-400' : 'text-green-400'}`}>
                  {telemetry.battery_voltage > 0 ? `${telemetry.battery_voltage.toFixed(1)}V / ${telemetry.battery_remaining}%` : 'N/A'}
                </span>
              </div>
            </div>
          </div>
          <button className="p-3 hover:bg-white/10 rounded-full transition-colors cursor-pointer text-gray-300 hover:text-white">
            <Settings size={20} />
          </button>
        </div>
      </div>

      {/* Main HUD overlay */}
      <div className="z-10 absolute bottom-6 right-6 pointer-events-none">
        <HUDComponent telemetry={telemetry} />
      </div>

      {/* Controls Overlay */}
      <div className="z-10 absolute bottom-6 left-6 w-80">
        <ControlsComponent telemetry={telemetry} sendCommand={sendCommand} />
      </div>
    </div>
  );
}

export default App;

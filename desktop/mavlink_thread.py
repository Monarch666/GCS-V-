import os
import time
import math
import logging
from PySide6.QtCore import QThread, Signal, Slot
from pymavlink import mavutil

os.environ["MAVLINK20"] = "1"
logging.basicConfig(level=logging.INFO)

class MavlinkThread(QThread):
    # Signals to communicate with the GUI (thread-safe)
    connection_status = Signal(bool)
    telemetry_update = Signal(dict)
    
    def __init__(self, connection_string="com5", parent=None):
        super().__init__(parent)
        self.connection_string = connection_string
        self.master = None
        self.running = True
        self.connected = False

    def run(self):
        while self.running:
            logging.info(f"Connecting to {self.connection_string}...")
            try:
                self.master = mavutil.mavlink_connection(self.connection_string, baud=115200, autoreconnect=True)
                msg = self.master.wait_heartbeat(timeout=5)
                
                # Check if we actually got a heartbeat message
                if not msg:
                    raise Exception("No heartbeat received (timeout)")

                self.connected = True
                self.connection_status.emit(True)
                logging.info("Heartbeat received!")

                # Request all data streams at 10Hz to ensure we get attitude/position from real Pixhawk
                self.master.mav.request_data_stream_send(
                    self.master.target_system, self.master.target_component,
                    mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

                last_heartbeat = time.time()

                # Continuous read loop
                while self.running and self.connected:
                    msg = self.master.recv_match(blocking=False)
                    if not msg:
                        # Check for link timeout (no messages for 5 seconds)
                        if time.time() - last_heartbeat > 5.0:
                            logging.warning("MAVLink connection timed out! No messages received.")
                            self.connected = False
                            break
                            
                        time.sleep(0.01)
                        continue

                    # We got a message, update timeout
                    last_heartbeat = time.time()

                    msg_type = msg.get_type()
                    if msg_type == 'BAD_DATA':
                        continue

                    data = msg.to_dict()
                    
                    # Send a structured dictionary to the GUI thread
                    if msg_type in ['ATTITUDE', 'GLOBAL_POSITION_INT', 'HEARTBEAT', 'SYS_STATUS']:
                        telemetry = {'type': msg_type, 'data': data}
                        self.telemetry_update.emit(telemetry)

            except Exception as e:
                logging.error(f"MAVLink Connection Error: {e}")
                
            # If we fall out of the try block or the inner while loop breaks, we are disconnected
            self.connected = False
            self.connection_status.emit(False)
            
            # Clean up the old master to free the COM port
            if self.master:
                try:
                    self.master.close()
                except:
                    pass
                self.master = None
                
            if self.running:
                logging.info("Attempting to reconnect in 3 seconds...")
                time.sleep(3)

    def stop(self):
        self.running = False
        if self.master:
            try:
                self.master.close()
            except:
                pass
            self.master = None

    @Slot(str, dict)
    def send_command(self, action, params=None):
        if not self.connected or not self.master:
            return
            
        logging.info(f"Sending command: {action} {params}")
        if action == 'arm':
            self.master.mav.command_long_send(
                self.master.target_system,
                self.master.target_component,
                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                0, 1, 0, 0, 0, 0, 0, 0
            )
        elif action == 'disarm':
            self.master.mav.command_long_send(
                self.master.target_system,
                self.master.target_component,
                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                0, 0, 0, 0, 0, 0, 0, 0
            )
        elif action == 'set_mode':
            if params and 'mode' in params:
                mode_str = params['mode']
                # Try to map string to mode ID
                mode_mapping = self.master.mode_mapping()
                if mode_mapping and mode_str in mode_mapping:
                    mode_id = mode_mapping[mode_str]
                    self.master.mav.set_mode_send(
                        self.master.target_system,
                        mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
                        mode_id
                    )

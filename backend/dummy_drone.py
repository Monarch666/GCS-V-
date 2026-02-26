import time
import math
import threading
from pymavlink import mavutil
import logging

logging.basicConfig(level=logging.INFO)

class DummyMAVLinkServer:
    def __init__(self, connection_string="tcpin:127.0.0.1:5760"):
        self.connection_string = connection_string
        # Let's bind to 0.0.0.0 in case localhost vs 127.0.0.1 is an issue
        self.master = mavutil.mavlink_connection('tcpin:0.0.0.0:5760')
        self.running = True
        
        self.armed = False
        self.mode = 0 # 0=STABILIZE
        
        # Flight state
        self.alt = 0.0
        self.heading = 0.0
        self.pitch = 0.0
        self.roll = 0.0
        self.lat = 37.7749 # SF
        self.lon = -122.4194

    def run(self):
        logging.info("Starting Dummy MAVLink Drone on tcpin:0.0.0.0:5760")
        logging.info("Waiting for GCS connection...")
        
        # We don't wait for heartbeat to send heartbeat. 
        # A drone continuously sends heartbeats.
        threading.Thread(target=self.receive_loop, daemon=True).start()
        
        # Telemetry loop
        t = 0
        while self.running:
            try:
                # Simulate some movement if armed
                if self.armed:
                    self.alt += 0.1 if self.alt < 50 else 0
                    self.lat += 0.000001
                    self.lon += 0.000001
                    self.heading = (self.heading + 1) % 360
                    self.pitch = math.sin(t) * 0.1
                    self.roll = math.cos(t) * 0.1
                else:
                    self.alt = max(0, self.alt - 0.5)

                # Send Heartbeat
                base_mode = mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
                if self.armed:
                    base_mode |= mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
                    
                self.master.mav.heartbeat_send(
                    mavutil.mavlink.MAV_TYPE_QUADROTOR,
                    mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                    base_mode,
                    self.mode,
                    mavutil.mavlink.MAV_STATE_ACTIVE if self.armed else mavutil.mavlink.MAV_STATE_STANDBY
                )

                # Send Attitude
                self.master.mav.attitude_send(
                    int(time.time() * 1000),
                    self.roll,
                    self.pitch,
                    math.radians(self.heading),
                    0, 0, 0
                )

                # Send Position
                self.master.mav.global_position_int_send(
                    int(time.time() * 1000),
                    int(self.lat * 1e7),
                    int(self.lon * 1e7),
                    int(self.alt * 1000),
                    int(self.alt * 1000),
                    int(100 if self.armed else 0), 0, 0,
                    int(self.heading * 100)
                )

                # Send Sys Status (Battery)
                self.master.mav.sys_status_send(
                    0, 0, 0,
                    500, # load
                    12500, # 12.5V
                    1500, # 15A
                    85, # 85% remaining
                    0, 0, 0, 0, 0, 0
                )
                
                t += 0.1
                time.sleep(0.1) # 10Hz
            except Exception as e:
                pass

    def receive_loop(self):
        while self.running:
            try:
                msg = self.master.recv_match(blocking=True)
                if not msg:
                    continue
                    
                if msg.get_type() == 'COMMAND_LONG':
                    if msg.command == mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM:
                        self.armed = (msg.param1 == 1)
                        logging.info(f"Drone {'ARMED' if self.armed else 'DISARMED'}")
                        # Send ACK
                        self.master.mav.command_ack_send(
                            msg.command,
                            mavutil.mavlink.MAV_RESULT_ACCEPTED
                        )
                elif msg.get_type() == 'SET_MODE':
                    self.mode = msg.custom_mode
                    logging.info(f"Drone mode set to {self.mode}")
            except Exception:
                pass

if __name__ == "__main__":
    server = DummyMAVLinkServer()
    server.run()

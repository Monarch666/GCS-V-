import time
import os
from pymavlink import mavutil

os.environ['MAVLINK20'] = '1'
connection_string = 'com5'

print(f"Connecting to {connection_string} at 115200 baud...")
master = mavutil.mavlink_connection(connection_string, baud=115200)
master.wait_heartbeat()
print(f"Heartbeat from system {master.target_system} component {master.target_component}")

master.mav.request_data_stream_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

print("Listening for GPS messages for 5 seconds...")
start_time = time.time()
while time.time() - start_time < 5:
    msg = master.recv_match(type=['GPS_RAW_INT', 'GLOBAL_POSITION_INT'], blocking=True, timeout=1.0)
    if not msg:
        continue
    if msg.get_type() == 'GPS_RAW_INT':
        print(f"GPS_RAW_INT: Fix Type: {msg.fix_type}, Satellites: {msg.satellites_visible}")
    elif msg.get_type() == 'GLOBAL_POSITION_INT':
        print(f"GLOBAL_POSITION_INT: Lat: {msg.lat}, Lon: {msg.lon}, Alt: {msg.alt}, Hdg: {msg.hdg}")

print("Done.")

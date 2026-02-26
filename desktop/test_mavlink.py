import time
import os
from pymavlink import mavutil

os.environ['MAVLINK20'] = '1'

connection_string = 'com5'
print(f"Connecting to {connection_string}")
try:
    master = mavutil.mavlink_connection(connection_string, baud=115200)
    print("Waiting for heartbeat...")
    msg = master.wait_heartbeat(timeout=10)
    if msg:
        print(f"Heartbeat from system (system {master.target_system} component {master.target_component})")
    else:
        print("Timeout waiting for heartbeat!")
except Exception as e:
    print(f"Error: {e}")

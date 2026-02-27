import asyncio
from pymavlink import mavutil
import logging

logging.basicConfig(level=logging.INFO)

class MavlinkHandler:
    def __init__(self, connection_string="tcp:127.0.0.1:5760", websocket_manager=None):
        self.connection_string = connection_string
        self.master = None
        self.is_connected = False
        self.websocket_manager = websocket_manager
        
    async def connect(self):
        logging.info(f"Connecting to MAVLink on {self.connection_string}...")
        try:
            # Setup MAVLink connection
            self.master = mavutil.mavlink_connection(self.connection_string)
            logging.info("Waiting for heartbeat...")
            
            # Since wait_heartbeat is blocking, we'll try to read it non-blocking
            while not self.is_connected:
                msg = self.master.recv_match(type='HEARTBEAT', blocking=False)
                if msg:
                    self.is_connected = True
                    logging.info("Heartbeat received, connected!")
                    break
                await asyncio.sleep(0.5)
                
            # Request all data streams
            self.master.mav.request_data_stream_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)
            
            # Explicitly request Position and Extra1 (GPS/Attitude) streams
            self.master.mav.request_data_stream_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_DATA_STREAM_POSITION, 10, 1)
            self.master.mav.request_data_stream_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_DATA_STREAM_EXTRA1, 10, 1)

            # Start reading loop
            asyncio.create_task(self.read_loop())
            
        except Exception as e:
            logging.error(f"Failed to connect: {e}")
            self.is_connected = False

    async def read_loop(self):
        if not self.is_connected:
            return
            
        while True:
            try:
                # recv_match is not async, but blocking=False makes it yield immediately
                msg = self.master.recv_match(blocking=False)
                if not msg:
                    await asyncio.sleep(0.01) # yield to event loop
                    continue

                msg_type = msg.get_type()
                if msg_type == 'BAD_DATA':
                    continue

                data = msg.to_dict()
                
                # We need to broadcast it to the connected frontend clients
                if msg_type in ['ATTITUDE', 'GLOBAL_POSITION_INT', 'HEARTBEAT', 'SYS_STATUS', 'VFR_HUD', 'NAV_CONTROLLER_OUTPUT', 'GPS_RAW_INT']:
                    if self.websocket_manager:
                        await self.websocket_manager.broadcast_json({"type": msg_type, "data": data})

            except Exception as e:
                logging.error(f"Error reading message: {e}")
                await asyncio.sleep(1)

    def process_command(self, cmd_data):
        action = cmd_data.get('action')
        logging.info(f"Received command: {cmd_data}")
        
        if not self.master:
            return
            
        if action == 'arm':
            # Force Arm
            self.master.mav.command_long_send(
                self.master.target_system,
                self.master.target_component,
                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                0,
                1, 0, 0, 0, 0, 0, 0
            )
        elif action == 'disarm':
            # Force Disarm
            self.master.mav.command_long_send(
                self.master.target_system,
                self.master.target_component,
                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                0,
                0, 0, 0, 0, 0, 0, 0
            )
        elif action == 'set_mode':
            mode = cmd_data.get('mode')
            if mode in self.master.mode_mapping():
                mode_id = self.master.mode_mapping()[mode]
                self.master.mav.set_mode_send(
                    self.master.target_system,
                    mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
                    mode_id
                )

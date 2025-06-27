#!/usr/bin/env python3
"""
MPP Solar Monitor for Home Assistant Add-on
Monitors inverter and publishes data to MQTT with Home Assistant discovery
"""

import os
import time
import json
import logging
import subprocess
import paho.mqtt.client as mqtt
from datetime import datetime
import sys

class MPPSolarMonitor:
    def __init__(self):
        # Get configuration from environment
        self.device_path = os.getenv('DEVICE_PATH', '/dev/hidraw0')
        self.protocol = os.getenv('PROTOCOL', 'PI16')
        self.mqtt_host = os.getenv('MQTT_HOST', 'core-mosquitto')
        self.mqtt_port = int(os.getenv('MQTT_PORT', '1883'))
        self.mqtt_user = os.getenv('MQTT_USER', '')
        self.mqtt_password = os.getenv('MQTT_PASSWORD', '')
        self.scan_interval = int(os.getenv('SCAN_INTERVAL', '30'))
        self.device_name = os.getenv('DEVICE_NAME', 'MPP Solar Inverter')
        self.debug = os.getenv('DEBUG', 'false').lower() == 'true'
        
        # Configure logging
        log_level = logging.DEBUG if self.debug else logging.INFO
        logging.basicConfig(
            level=log_level, 
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.StreamHandler(sys.stdout)]
        )
        self.logger = logging.getLogger(__name__)
        
        # MQTT setup
        self.mqtt_client = None
        self.base_topic = "homeassistant/sensor/mpp_solar"
        self.discovery_prefix = "homeassistant"
        self.connected = False
        
        # Sensor definitions with broader compatibility
        self.sensors = {
            'grid_voltage': {'unit': 'V', 'device_class': 'voltage', 'name': 'Grid Voltage'},
            'grid_frequency': {'unit': 'Hz', 'device_class': 'frequency', 'name': 'Grid Frequency'},
            'ac_output_voltage': {'unit': 'V', 'device_class': 'voltage', 'name': 'AC Output Voltage'},
            'ac_output_frequency': {'unit': 'Hz', 'device_class': 'frequency', 'name': 'AC Output Frequency'},
            'ac_output_active_power': {'unit': 'W', 'device_class': 'power', 'name': 'AC Output Power'},
            'ac_output_apparent_power': {'unit': 'VA', 'device_class': 'apparent_power', 'name': 'AC Output Apparent Power'},
            'battery_voltage': {'unit': 'V', 'device_class': 'voltage', 'name': 'Battery Voltage'},
            'battery_capacity': {'unit': '%', 'device_class': 'battery', 'name': 'Battery Capacity'},
            'battery_discharge_current': {'unit': 'A', 'device_class': 'current', 'name': 'Battery Discharge Current'},
            'battery_charging_current': {'unit': 'A', 'device_class': 'current', 'name': 'Battery Charging Current'},
            'inverter_heat_sink_temperature': {'unit': '°C', 'device_class': 'temperature', 'name': 'Inverter Temperature'},
            'pv_input_voltage': {'unit': 'V', 'device_class': 'voltage', 'name': 'PV Input Voltage'},
            'pv_input_current': {'unit': 'A', 'device_class': 'current', 'name': 'PV Input Current'},
            'pv_input_power': {'unit': 'W', 'device_class': 'power', 'name': 'PV Input Power'},
            'load_percentage': {'unit': '%', 'device_class': 'power_factor', 'name': 'Load Percentage'},
        }
        
        # Device serial for unique identification
        self.device_serial = None
        
    def connect_mqtt(self):
        """Connect to MQTT broker"""
        try:
            self.mqtt_client = mqtt.Client()
            
            if self.mqtt_user:
                self.mqtt_client.username_pw_set(self.mqtt_user, self.mqtt_password)
            
            self.mqtt_client.on_connect = self.on_mqtt_connect
            self.mqtt_client.on_disconnect = self.on_mqtt_disconnect
            self.mqtt_client.on_log = self.on_mqtt_log if self.debug else None
            
            self.logger.info(f"Connecting to MQTT broker {self.mqtt_host}:{self.mqtt_port}")
            self.mqtt_client.connect(self.mqtt_host, self.mqtt_port, 60)
            self.mqtt_client.loop_start()
            
            # Wait for connection
            for i in range(10):
                if self.connected:
                    return True
                time.sleep(1)
            
            self.logger.error("MQTT connection timeout")
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to connect to MQTT: {e}")
            return False
    
    def on_mqtt_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.logger.info("✅ Connected to MQTT broker")
            self.connected = True
            self.publish_discovery()
        else:
            self.logger.error(f"❌ Failed to connect to MQTT, return code {rc}")
            self.connected = False
    
    def on_mqtt_disconnect(self, client, userdata, rc):
        self.logger.warning("Disconnected from MQTT broker")
        self.connected = False
    
    def on_mqtt_log(self, client, userdata, level, buf):
        self.logger.debug(f"MQTT: {buf}")
    
    def get_device_serial(self):
        """Get device serial number for unique identification"""
        if self.device_serial:
            return self.device_serial
            
        try:
            cmd = ['mpp-solar', '-p', self.device_path, '-P', self.protocol, '-c', 'QID']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Try to extract serial from output
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if 'serial' in line.lower() or 'id' in line.lower():
                        parts = line.split(':')
                        if len(parts) > 1:
                            self.device_serial = parts[1].strip()
                            break
                
                if not self.device_serial:
                    # Use a hash of the device path as fallback
                    self.device_serial = f"mpp_solar_{hash(self.device_path) % 10000:04d}"
                    
            else:
                self.device_serial = f"mpp_solar_{hash(self.device_path) % 10000:04d}"
                
        except Exception as e:
            self.logger.debug(f"Failed to get device serial: {e}")
            self.device_serial = f"mpp_solar_{hash(self.device_path) % 10000:04d}"
        
        return self.device_serial
    
    def publish_discovery(self):
        """Publish Home Assistant discovery messages"""
        self.logger.info("Publishing Home Assistant discovery messages...")
        
        device_serial = self.get_device_serial()
        device_info = {
            "identifiers": [f"mpp_solar_{device_serial}"],
            "name": self.device_name,
            "manufacturer": "MPP Solar",
            "model": "Solar Inverter",
            "sw_version": "1.0.2",
            "via_device": f"mpp_solar_{device_serial}"
        }
        
        published_count = 0
        for sensor_key, sensor_info in self.sensors.items():
            try:
                discovery_topic = f"{self.discovery_prefix}/sensor/mpp_solar_{sensor_key}/config"
                
                discovery_payload = {
                    "name": f"MPP Solar {sensor_info['name']}",
                    "unique_id": f"mpp_solar_{device_serial}_{sensor_key}",
                    "state_topic": f"{self.base_topic}/{sensor_key}/state",
                    "unit_of_measurement": sensor_info['unit'],
                    "device_class": sensor_info['device_class'],
                    "state_class": "measurement",
                    "device": device_info,
                    "availability_topic": f"{self.base_topic}/availability",
                    "payload_available": "online",
                    "payload_not_available": "offline"
                }
                
                result = self.mqtt_client.publish(discovery_topic, json.dumps(discovery_payload), retain=True)
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    published_count += 1
                    self.logger.debug(f"Published discovery for {sensor_key}")
                else:
                    self.logger.warning(f"Failed to publish discovery for {sensor_key}")
                    
            except Exception as e:
                self.logger.error(f"Error publishing discovery for {sensor_key}: {e}")
        
        # Publish availability
        self.mqtt_client.publish(f"{self.base_topic}/availability", "online", retain=True)
        
        self.logger.info(f"Published discovery for {published_count}/{len(self.sensors)} sensors")
    
    def get_inverter_data(self):
        """Get data from inverter using mpp-solar"""
        try:
            # Build command - try JSON output first
            cmd = ['mpp-solar', '-p', self.device_path, '-P', self.protocol, '-c', 'QPIGS']
            
            self.logger.debug(f"Running command: {' '.join(cmd)}")
            
            # Execute command
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0:
                self.logger.debug(f"Command output: {result.stdout}")
                return self.parse_mpp_output(result.stdout)
            else:
                self.logger.error(f"Command failed (rc={result.returncode}): {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            self.logger.error("Command timed out")
            return None
        except Exception as e:
            self.logger.error(f"Error getting inverter data: {e}")
            return None
    
    def parse_mpp_output(self, output):
        """Parse mpp-solar output into structured data"""
        if not output:
            return {}
            
        data = {}
        lines = output.strip().split('\n')
        
        # Find data section (after dashes line)
        data_start = False
        for line in lines:
            if '----' in line:
                data_start = True
                continue
                
            if data_start and line.strip():
                # Parse line format: "Parameter: value unit"
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        param_name = parts[0].strip()
                        value_part = parts[1].strip()
                        
                        # Extract value and unit
                        value_parts = value_part.split()
                        if value_parts:
                            try:
                                # Try to convert to number
                                value_str = value_parts[0]
                                if '.' in value_str:
                                    value = float(value_str)
                                else:
                                    value = int(value_str)
                                
                                # Create entity-friendly key
                                key = param_name.lower().replace(' ', '_').replace('-', '_')
                                key = ''.join(c for c in key if c.isalnum() or c == '_')
                                
                                data[key] = value
                                self.logger.debug(f"Parsed: {key} = {value}")
                                
                            except ValueError:
                                # Keep as string for non-numeric values
                                self.logger.debug(f"Non-numeric value: {param_name} = {value_part}")
        
        return data
    
    def publish_sensor_data(self, data):
        """Publish sensor data to MQTT"""
        if not data:
            self.logger.warning("No data to publish")
            return
        
        published_count = 0
        
        for sensor_key in self.sensors.keys():
            if sensor_key in data:
                value = data[sensor_key]
                topic = f"{self.base_topic}/{sensor_key}/state"
                
                try:
                    result = self.mqtt_client.publish(topic, str(value))
                    if result.rc == mqtt.MQTT_ERR_SUCCESS:
                        published_count += 1
                        self.logger.debug(f"Published {sensor_key}: {value}")
                    else:
                        self.logger.warning(f"Failed to publish {sensor_key}")
                except Exception as e:
                    self.logger.error(f"Failed to publish {sensor_key}: {e}")
        
        if published_count > 0:
            self.logger.info(f"📊 Published {published_count} sensor values")
        else:
            self.logger.warning("No sensor data published - check sensor mappings")
            if self.debug:
                self.logger.debug(f"Available data keys: {list(data.keys())}")
                self.logger.debug(f"Expected sensor keys: {list(self.sensors.keys())}")
    
    def run(self):
        """Main monitoring loop"""
        self.logger.info("🚀 Starting MPP Solar Monitor")
        self.logger.info(f"Device: {self.device_path}")
        self.logger.info(f"Protocol: {self.protocol}")
        self.logger.info(f"MQTT: {self.mqtt_host}:{self.mqtt_port}")
        
        # Connect to MQTT
        if not self.connect_mqtt():
            self.logger.error("Failed to connect to MQTT, exiting")
            return 1
        
        self.logger.info(f"⏱️  Monitoring every {self.scan_interval} seconds")
        
        consecutive_failures = 0
        max_failures = 5
        
        try:
            while True:
                try:
                    # Get inverter data
                    data = self.get_inverter_data()
                    
                    if data:
                        # Publish to MQTT
                        self.publish_sensor_data(data)
                        consecutive_failures = 0
                    else:
                        consecutive_failures += 1
                        self.logger.warning(f"No data received from inverter (failure {consecutive_failures}/{max_failures})")
                        
                        if consecutive_failures >= max_failures:
                            self.logger.error("Too many consecutive failures, publishing offline status")
                            self.mqtt_client.publish(f"{self.base_topic}/availability", "offline", retain=True)
                        
                    # Wait for next scan
                    time.sleep(self.scan_interval)
                    
                except KeyboardInterrupt:
                    self.logger.info("Received shutdown signal")
                    break
                except Exception as e:
                    self.logger.error(f"Error in monitoring loop: {e}")
                    consecutive_failures += 1
                    time.sleep(min(5, self.scan_interval))  # Short delay before retry
        
        finally:
            # Cleanup
            if self.mqtt_client and self.connected:
                self.mqtt_client.publish(f"{self.base_topic}/availability", "offline", retain=True)
                self.mqtt_client.loop_stop()
                self.mqtt_client.disconnect()
            
            self.logger.info("Monitor stopped")
        
        return 0

if __name__ == "__main__":
    monitor = MPPSolarMonitor()
    exit_code = monitor.run()
    sys.exit(exit_code)
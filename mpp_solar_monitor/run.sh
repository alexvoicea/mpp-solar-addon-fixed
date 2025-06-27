#!/usr/bin/with-contenv bashio

set -e

bashio::log.info "Starting MPP Solar Monitor Add-on..."

# Get configuration
DEVICE_PATH=$(bashio::config 'device_path')
PROTOCOL=$(bashio::config 'protocol')
MQTT_HOST=$(bashio::config 'mqtt_host')
MQTT_PORT=$(bashio::config 'mqtt_port')
MQTT_USER=$(bashio::config 'mqtt_user')
MQTT_PASSWORD=$(bashio::config 'mqtt_password')
SCAN_INTERVAL=$(bashio::config 'scan_interval')
DEVICE_NAME=$(bashio::config 'device_name')
DEBUG=$(bashio::config 'debug')

bashio::log.info "Configuration:"
bashio::log.info "  Device: ${DEVICE_PATH}"
bashio::log.info "  Protocol: ${PROTOCOL}"
bashio::log.info "  MQTT Host: ${MQTT_HOST}:${MQTT_PORT}"
bashio::log.info "  Scan Interval: ${SCAN_INTERVAL}s"
bashio::log.info "  Debug: ${DEBUG}"

# Check if device exists
if [[ ! -e "${DEVICE_PATH}" ]]; then
    bashio::log.error "Device ${DEVICE_PATH} not found!"
    bashio::log.info "Available devices:"
    ls -la /dev/hidraw* /dev/ttyUSB* /dev/ttyACM* /dev/serial/by-id/* 2>/dev/null || bashio::log.warning "No devices found"
    
    # Try to find alternative devices
    bashio::log.info "Searching for alternative devices..."
    if ls /dev/hidraw* 1> /dev/null 2>&1; then
        for device in /dev/hidraw*; do
            bashio::log.info "Found HID device: $device"
        done
    fi
    
    if ls /dev/ttyUSB* 1> /dev/null 2>&1; then
        for device in /dev/ttyUSB*; do
            bashio::log.info "Found USB device: $device"
        done
    fi
    
    bashio::log.error "Please check your device configuration and restart the add-on"
    exit 1
fi

# Set device permissions
bashio::log.info "Setting device permissions..."
chmod 666 "${DEVICE_PATH}" 2>/dev/null || bashio::log.warning "Could not set device permissions"

# Test communication
bashio::log.info "Testing communication with inverter..."
timeout 10 mpp-solar -p "${DEVICE_PATH}" -P "${PROTOCOL}" -c QID 2>/dev/null >/dev/null
if [ $? -eq 0 ]; then
    bashio::log.info "✅ Communication test successful"
else
    bashio::log.warning "❌ Communication test failed, but continuing..."
    bashio::log.info "Testing with alternative command..."
    timeout 10 mpp-solar -p "${DEVICE_PATH}" -P "${PROTOCOL}" -c QPIGS 2>/dev/null >/dev/null
    if [ $? -eq 0 ]; then
        bashio::log.info "✅ Alternative communication test successful"
    else
        bashio::log.warning "Both communication tests failed - check device and protocol settings"
    fi
fi

# Export configuration as environment variables
export DEVICE_PATH
export PROTOCOL
export MQTT_HOST
export MQTT_PORT
export MQTT_USER
export MQTT_PASSWORD
export SCAN_INTERVAL
export DEVICE_NAME
export DEBUG

# Start the Python monitor
bashio::log.info "Starting Python monitor script..."
exec python3 /app/mpp_monitor.py
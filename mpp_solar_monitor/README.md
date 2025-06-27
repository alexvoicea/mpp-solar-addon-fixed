# MPP Solar Monitor Add-on

Monitor your MPP Solar inverter and automatically publish sensor data to Home Assistant via MQTT.

## About

This add-on connects to your MPP Solar inverter via USB/HID connection and publishes real-time data to Home Assistant through MQTT with automatic device discovery.

## Installation

1. Add this repository to your Home Assistant:
   - Supervisor → Add-on Store → ⋮ → Repositories
   - Add: `https://github.com/9991119990/mpp-solar-addon-fixed`

2. Install the "MPP Solar Monitor" add-on

3. Configure the add-on (see Configuration section)

4. Start the add-on

## Configuration

```yaml
device_path: "/dev/hidraw0"
protocol: "PI16"
mqtt_host: "core-mosquitto"
mqtt_port: 1883
mqtt_user: ""
mqtt_password: ""
scan_interval: 30
device_name: "MPP Solar Inverter"
debug: false
```

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `device_path` | Path to the device (HID or serial) | `/dev/hidraw0` |
| `protocol` | Communication protocol | `PI16` |
| `mqtt_host` | MQTT broker hostname | `core-mosquitto` |
| `mqtt_port` | MQTT broker port | `1883` |
| `mqtt_user` | MQTT username (optional) | `""` |
| `mqtt_password` | MQTT password (optional) | `""` |
| `scan_interval` | Data collection interval (seconds) | `30` |
| `device_name` | Friendly name for the device | `MPP Solar Inverter` |
| `debug` | Enable debug logging | `false` |

### Device Path Options

- **HID devices**: `/dev/hidraw0`, `/dev/hidraw1`, etc.
- **USB Serial**: `/dev/ttyUSB0`, `/dev/ttyUSB1`, etc.
- **Serial by ID**: `/dev/serial/by-id/usb-...`

### Protocol Options

- **PI16**: Recommended for most MPP Solar inverters
- **PI30**: For older models
- **PI18**: Alternative protocol

## Supported Sensors

The add-on automatically creates the following sensors in Home Assistant:

- **Grid Voltage & Frequency**
- **AC Output Voltage, Frequency & Power**
- **Battery Voltage, Capacity & Current**
- **Inverter Temperature**
- **PV Input Voltage, Current & Power**
- **Load Percentage**

## Troubleshooting

### Add-on won't start

1. Check the add-on logs for error messages
2. Verify your inverter is connected via USB
3. Ensure the device path is correct

### No data received

```bash
# Test communication manually
mpp-solar -p /dev/hidraw0 -P PI16 -c QPIGS
```

### Permission denied

The add-on runs with necessary privileges. If you still get permission errors:

1. Check if the device exists: `ls -la /dev/hidraw*`
2. Try different device paths
3. Restart the add-on

### MQTT connection issues

1. Verify MQTT broker is running (Mosquitto broker add-on)
2. Check MQTT credentials if authentication is enabled
3. Ensure network connectivity

### No sensors in Home Assistant

1. Check MQTT integration is configured
2. Look for discovery messages in MQTT logs
3. Verify MQTT topic structure: `homeassistant/sensor/mpp_solar_*/config`

## Advanced Configuration

### Custom Device Detection

If your device isn't at `/dev/hidraw0`, check available devices:

```bash
# In add-on terminal or SSH
ls -la /dev/hidraw*
ls -la /dev/ttyUSB*
ls -la /dev/serial/by-id/
```

### Multiple Inverters

To monitor multiple inverters, install multiple instances of this add-on with different configurations.

## Support

For issues and support:
- Check the [GitHub Issues](https://github.com/9991119990/mpp-solar-addon-fixed/issues)
- Enable debug logging for detailed troubleshooting
- Include add-on logs when reporting issues

## Credits

Based on the excellent [mpp-solar](https://github.com/jblance/mpp-solar) library by jblance.
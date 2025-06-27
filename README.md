# MPP Solar Add-ons Repository (Fixed)

Home Assistant add-ons for monitoring MPP Solar inverters with full HA OS compatibility.

[![GitHub release](https://img.shields.io/github/release/9991119990/mpp-solar-addon-fixed.svg)](https://github.com/9991119990/mpp-solar-addon-fixed/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Add-ons

### 🔋 MPP Solar Monitor

Monitor your MPP Solar inverter and automatically publish sensor data to Home Assistant via MQTT.

**Features:**
- ✅ **Full Home Assistant OS compatibility**
- ✅ **Automatic device discovery via MQTT**
- ✅ **Multiple protocol support** (PI16, PI30, PI18)
- ✅ **HID and USB Serial device support**
- ✅ **Real-time monitoring** with configurable intervals
- ✅ **Comprehensive sensor coverage**
- ✅ **Debug logging** for troubleshooting
- ✅ **Proper error handling and recovery**

## 🚀 Quick Installation

### Method 1: Add Repository to Home Assistant

1. **Open Home Assistant**
2. **Navigate to Supervisor → Add-on Store**
3. **Click ⋮ (menu) → Repositories**
4. **Add this repository:**
   ```
   https://github.com/9991119990/mpp-solar-addon-fixed
   ```
5. **Find "MPP Solar Monitor" in the add-on store**
6. **Click Install**

### Method 2: Local Installation

```bash
# SSH into Home Assistant
cd /addons/local
git clone https://github.com/9991119990/mpp-solar-addon-fixed.git
mv mpp-solar-addon-fixed/mpp_solar_monitor ./
ha addons reload
```

## ⚙️ Configuration

### Basic Configuration

```yaml
device_path: "/dev/hidraw0"
protocol: "PI16"
mqtt_host: "core-mosquitto"
mqtt_port: 1883
scan_interval: 30
```

### Advanced Configuration

```yaml
device_path: "/dev/hidraw0"
protocol: "PI16"
mqtt_host: "core-mosquitto"
mqtt_port: 1883
mqtt_user: "your_mqtt_user"
mqtt_password: "your_mqtt_password"
scan_interval: 30
device_name: "My Solar Inverter"
debug: true
```

## 📊 Supported Sensors

The add-on automatically creates these sensors in Home Assistant:

### Power & Energy
- **AC Output Voltage, Frequency & Power**
- **Grid Voltage & Frequency**
- **PV Input Voltage, Current & Power**
- **Load Percentage**

### Battery Monitoring
- **Battery Voltage & Capacity**
- **Battery Charging/Discharge Current**

### System Status
- **Inverter Temperature**
- **Device Availability Status**

## 🔧 Device Compatibility

### Tested Devices
- **PIP5048MG** ✅
- **EASUN Inverters** ✅
- **Most MPP Solar compatible inverters** ✅

### Supported Connections
- **HID devices**: `/dev/hidraw0`, `/dev/hidraw1`
- **USB Serial**: `/dev/ttyUSB0`, `/dev/ttyUSB1`
- **Serial by ID**: `/dev/serial/by-id/usb-...`

### Supported Protocols
- **PI16**: Recommended for most modern inverters
- **PI30**: For older/alternative models
- **PI18**: Additional protocol support

## 🛠️ Troubleshooting

### Add-on Not Visible

1. **Enable Advanced Mode** in your user profile
2. **Restart Supervisor**: `ha supervisor restart`
3. **Reload Add-ons**: `ha addons reload`
4. **Check Supervisor logs** for errors

### Communication Issues

```bash
# Test device detection
ls -la /dev/hidraw* /dev/ttyUSB*

# Test communication
mpp-solar -p /dev/hidraw0 -P PI16 -c QPIGS
```

### MQTT Problems

1. **Install Mosquitto Broker** add-on if not already installed
2. **Configure MQTT integration** in Home Assistant
3. **Check MQTT credentials** if authentication is enabled

### No Sensors Appearing

1. **Check MQTT integration** is configured
2. **Look for discovery messages** in MQTT logs
3. **Enable debug logging** in add-on configuration
4. **Restart the add-on** after configuration changes

## 📋 Requirements

- **Home Assistant OS** or **Home Assistant Supervised**
- **MPP Solar compatible inverter** with USB connection
- **MQTT broker** (Mosquitto add-on recommended)
- **MQTT integration** configured in Home Assistant

## 🤝 Support & Contributing

### Getting Help

1. **Check the [troubleshooting guide](mpp_solar_monitor/README.md)**
2. **Enable debug logging** for detailed information
3. **Open an issue** with logs and configuration details

### Contributing

- **Bug reports**: [GitHub Issues](https://github.com/9991119990/mpp-solar-addon-fixed/issues)
- **Feature requests**: [GitHub Discussions](https://github.com/9991119990/mpp-solar-addon-fixed/discussions)
- **Pull requests**: Welcome for improvements and fixes

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Credits

- Based on the excellent [mpp-solar](https://github.com/jblance/mpp-solar) library by jblance
- Inspired by the Home Assistant community's work on solar monitoring
- Thanks to all contributors and testers

---

**⭐ If this add-on helps you monitor your solar system, please give it a star!**
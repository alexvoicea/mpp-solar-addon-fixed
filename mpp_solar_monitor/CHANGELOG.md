# Changelog

## [1.0.2] - 2025-01-27

### Added
- Fixed add-on structure to meet Home Assistant requirements
- Enhanced device detection and error handling
- Support for multiple device types (HID, USB Serial)
- Comprehensive sensor mapping for inverter parameters
- Debug logging option for troubleshooting
- Availability status for MQTT sensors
- Better error recovery and connection handling

### Fixed
- Corrected config.yaml format with all required fields
- Fixed Docker labels and build configuration
- Improved MQTT discovery payload structure
- Enhanced device permission handling
- Fixed startup and shutdown procedures

### Technical Changes
- Added proper startup/boot configuration
- Enhanced privilege mapping for device access
- Improved Python script with better error handling
- Added comprehensive logging and debug options
- Fixed schema validation for configuration options

### Supported Sensors
- Grid voltage and frequency monitoring
- AC output parameters (voltage, frequency, power)
- Battery status (voltage, capacity, charging/discharge current)
- Solar panel input monitoring (voltage, current, power)
- Inverter temperature and load percentage
- Device availability status

## [1.0.1] - 2025-01-27

### Added
- Initial release with basic functionality
- HID device support for MPP Solar inverters
- MQTT integration with Home Assistant discovery

### Known Issues
- Configuration format not fully compliant with HA requirements
- Limited error handling for device communication
# mysensingv2

A collection of Python scripts using `pywifi` and `scapy` to intelligently monitor Wi-Fi events, data bursts, and Quality of Service (QoS) frames in real-time.

## Features
- **WiFi Network Scanner (`scan_wifi.py`)**: Actively polls for nearby SSIDs, logging their signal strength via generic standard scanning.
- **Continuous Event Sniffer (`wifi_monitor.py`)**: Places a compatible interface into monitor mode and continuously hops 2.4 GHz channels while passively sniffing the air for new devices and data bursts.
- **Targeted QoS Listener (`qos_null_monitor.py`)**: Passively watches for specific hardware MAC addresses via QoS Null frames, avoiding active discovery noise and conserving CPU load.

## Environment Setup
1. Create a Python 3 virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install pywifi scapy
   ```

## Usage
Running the passive sniffer scripts requires placing your Wi-Fi interface into monitor mode. *Note: Most built-in Wi-Fi cards do not support monitor mode, so you may need a compatible USB Wi-Fi adapter.*

```bash
# Bring down the interface
sudo ip link set wlan0 down
# Set to monitor mode
sudo iw dev wlan0 set type monitor
# Bring it back up
sudo ip link set wlan0 up
```

Then run the scripts with root privileges (required for raw packet sniffing):
```bash
sudo venv/bin/python wifi_monitor.py
```

## License
This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.

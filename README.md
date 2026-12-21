# wifi-sensing

A collection of Python scripts using `pywifi` and `scapy` to intelligently monitor Wi-Fi events, data bursts, and Quality of Service (QoS) frames in real-time — a Wi-Fi sensing experiment bench, not a finished product.

## Features
- **WiFi Network Scanner (`scan_wifi.py`)**: Actively polls for nearby SSIDs, logging their signal strength via generic standard scanning (uses `pywifi`).
- **Continuous Event Sniffer (`wifi_monitor.py`)**: Places a compatible interface into monitor mode and continuously hops 2.4 GHz channels while passively sniffing the air for new devices and data bursts.
- **Targeted QoS Listener (`qos_null_monitor.py`)**: Passively watches for specific hardware MAC addresses via QoS Null frames, avoiding active discovery noise and conserving CPU load.
- **Passive dashboards**: `broadcast.py` (live beacon/AP monitoring) and `active.py` (non-beacon traffic with signal history and spike detection), built on shared helpers in `wifi_common.py`.
- **Sensing detectors**: `detector.py` (high-rate Null Data / QoS Null stream detection) and `slow-detector.py` (bursty, low-rate "time-lapse" variant).
- **Device hunting**: `esp-hunter.py` (RF-proximity "Geiger counter" for a specific MAC) and `esp-plot.py` (plots its CSV session logs).
- **Templates and analysis**: `activity_detector.py` (a CSI activity-detection **template** — raw CSI needs specialised firmware such as Nexmon or the ESP32 CSI tool, so it does nothing on a stock adapter), `event.py`, `analyze_events.py` (summarises `target_events_*.csv` session logs).

## Environment Setup
1. Create a Python 3 virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt   # scapy
   pip install pywifi                # only scan_wifi.py needs it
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

Before running, edit the hardcoded constants at the top of each sniffer — the interface name (`IFACE`) and, where present, the watched device MAC (`TARGET_MAC`) are set for the author's own adapter and are not CLI flags.

## Validation status

This is an experiment bench. The committed `target_events.csv` is an empty
template (header only) and no detection runs are documented in-repo, so the
detectors' behaviour against a real Wi-Fi sensing transmitter is unverified.
`winternet-iot.txt` is a raw capture-session transcript from device-hunting
runs. Hardware used: a monitor-mode-capable USB adapter on Linux.

---

Copyright © 2026 Dan Park.
Released under the [Apache License 2.0](LICENSE).
Made with ❤️ in California.

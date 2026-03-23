import os
import time
import threading
from scapy.all import sniff, Dot11Beacon, Dot11, RadioTap

# The interface you successfully put into monitor mode
IFACE = "wlx00c0ca846942"

# State trackers
known_ssids = set()
packet_counts = {}

def channel_hopper():
    """Continuously hop through 2.4GHz Wi-Fi channels."""
    # Standard 2.4 GHz channels 1 through 13
    channels = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    while True:
        for ch in channels:
            # Change the Wi-Fi card channel using iw (requires sudo)
            os.system(f"iw dev {IFACE} set channel {ch} > /dev/null 2>&1")
            
            # Stay on the channel for half a second before hopping
            time.sleep(0.5)

def packet_handler(pkt):
    global known_ssids, packet_counts

    # 1. Beacons announce network names and signal strengths
    if pkt.haslayer(Dot11Beacon):
        ssid = pkt.info.decode("utf-8", errors="ignore")
        if not ssid:
            ssid = "<Hidden>"

        # Extract signal strength from the RadioTap header
        signal = None
        if pkt.haslayer(RadioTap) and hasattr(pkt[RadioTap], 'dbm_antsignal'):
            signal = pkt[RadioTap].dbm_antsignal

        if ssid not in known_ssids:
            known_ssids.add(ssid)
            # Print the channel as well to confirm hopping is working
            try:
                channel = int(ord(pkt[Dot11Beacon].network_stats().get("channel")))
            except:
                channel = "?"
            print(f"[EVENT] New Network Detected: {ssid:<20} (Signal: {signal} dBm, Ch: {channel})")

    # 2. Data frames indicate active traffic
    if pkt.haslayer(Dot11) and pkt.type == 2:
        src_mac = pkt.addr2
        if src_mac:
            packet_counts[src_mac] = packet_counts.get(src_mac, 0) + 1
            
            # Burst detection mapping: alert every 100 packets seen
            if packet_counts[src_mac] % 100 == 0:
                print(f"[EVENT] Data Burst! Device {src_mac} just reached {packet_counts[src_mac]} packets!")

if __name__ == "__main__":
    print(f"Starting channel hopper on {IFACE}...")
    # Start the hopper in the background
    hopper_thread = threading.Thread(target=channel_hopper, daemon=True)
    hopper_thread.start()

    print(f"Sniffing for events on {IFACE}. Press Ctrl+C to stop.")
    try:
        sniff(iface=IFACE, prn=packet_handler, store=0)
    except PermissionError:
        print("Permission denied! Please run the script with 'sudo'.")

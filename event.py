from scapy.all import sniff, Dot11Beacon, Dot11, RadioTap
import time
import threading
import os

IFACE = "wlx00c0ca846942"
TARGET_MAC = "26:4c:ab:ae:fb:25".lower()

known_aps = {}  # BSSID (MAC) -> SSID (Wi-Fi Name)
packet_counts = {}

def channel_hopper():
    """Continuously hop through 2.4GHz Wi-Fi channels."""
    channels = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    while True:
        for ch in channels:
            os.system(f"iw dev {IFACE} set channel {ch} > /dev/null 2>&1")
            time.sleep(0.5)

def packet_handler(pkt):
    global packet_counts, known_aps

    if not pkt.haslayer(Dot11): return

    # --- 1. ALWAYS map Beacons in the background ---
    # This continuously learns the names of Access Points all around you
    if pkt.haslayer(Dot11Beacon):
        bssid = str(pkt.addr3).lower() if pkt.addr3 else ""
        ssid = pkt.info.decode("utf-8", errors="ignore") or "<Hidden>"
        if bssid and bssid not in known_aps:
            known_aps[bssid] = ssid
            print(f"  [+] Background Mapper found AP: '{ssid}' ({bssid})")

    # --- 2. Extract MACs and see if TARGET is involved ---
    macs = [
        str(pkt.addr1).lower() if pkt.addr1 else "",
        str(pkt.addr2).lower() if pkt.addr2 else "",
        str(pkt.addr3).lower() if pkt.addr3 else "",
    ]

    # If the target is NOT involved in this specific packet, ignore it
    if TARGET_MAC not in macs:
        return

    # From here down, the packet DEFINITELY involves our target! 
    # Let's extract signal strength.
    signal = None
    if pkt.haslayer(RadioTap) and hasattr(pkt[RadioTap], 'dbm_antsignal'):
        signal = pkt[RadioTap].dbm_antsignal

    # Automatically swap boring MAC addresses for Wi-Fi Names if we mapped them
    def resolve_mac(mac):
        if mac in known_aps:
            return f"{known_aps[mac]} (AP)"
        if mac == "ff:ff:ff:ff:ff:ff":
            return "EVERYONE (Broadcast)"
        return mac

    # Determine direction of targeted traffic
    if str(pkt.addr2).lower() == TARGET_MAC:
        direction = "-->"
        other_device = resolve_mac(str(pkt.addr1).lower())
    elif str(pkt.addr1).lower() == TARGET_MAC:
        direction = "<--"
        other_device = resolve_mac(str(pkt.addr2).lower())
    else:
        direction = "<->"
        other_device = resolve_mac(str(pkt.addr3).lower())

    # Ensure Beacons from Target look clean
    if pkt.haslayer(Dot11Beacon):
        ssid = pkt.info.decode("utf-8", errors="ignore") or "<Hidden>"
        print(f"[BEACON] Target is broadcasting: '{ssid}' | Sig: {signal}dBm")
        return

    # Data packets
    if pkt.type == 2:
        src_mac = str(pkt.addr2).lower() if pkt.addr2 else "unknown"
        packet_counts[src_mac] = packet_counts.get(src_mac, 0) + 1

        if pkt.subtype == 12:
            print(f"[QOS NULL] Target {direction} {other_device} | Sig: {signal}dBm")

        if packet_counts[src_mac] % 100 == 0:
            print(f"[BURST] Target {direction} {other_device} (100 packets) | Sig: {signal}dBm")

    # Other frames (Management/Control)
    elif pkt.type in [0, 1]:  
        frame_type = {0: "Management", 1: "Control"}[pkt.type]
        print(f"[{frame_type}] Target {direction} {other_device} (subtype {pkt.subtype}) | Sig: {signal}dBm")


if __name__ == "__main__":
    print(f"Starting channel hopper on {IFACE}...")
    hopper_thread = threading.Thread(target=channel_hopper, daemon=True)
    hopper_thread.start()

    print(f"Listening on '{IFACE}' for Target: {TARGET_MAC}")
    print("Simultaneously listening for Beacons in the background to map names...")
    print("Legend:  --> Target sends,  <-- Target receives")
    print("Press Ctrl+C to stop.")
    
    try:
        sniff(iface=IFACE, prn=packet_handler, store=0)
    except PermissionError:
        print("Permission denied! Please run the script with 'sudo'.")

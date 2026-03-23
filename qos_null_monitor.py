import os
import time
import threading
from scapy.all import sniff, Dot11, RadioTap

IFACE = "wlx00c0ca846942"
TARGET_MAC = "26:4c:ab:ae:fb:25".lower()

def channel_hopper():
    """Continuously hop through 2.4GHz Wi-Fi channels."""
    channels = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    while True:
        for ch in channels:
            os.system(f"iw dev {IFACE} set channel {ch} > /dev/null 2>&1")
            time.sleep(0.5)

def qos_null_handler(pkt):
    # QoS Null is a Data frame (type 2) with subtype 12 (binary 1100)
    if pkt.haslayer(Dot11) and pkt.type == 2 and pkt.subtype == 12:
        # Extract source and destination MAC safely
        src_mac = str(pkt.addr2).lower() if pkt.addr2 else ""
        dst_mac = str(pkt.addr1).lower() if pkt.addr1 else ""
        
        # Check if our target MAC is involved in this conversation
        if TARGET_MAC in (src_mac, dst_mac):
            # Extract signal strength from the RadioTap header
            signal = None
            if pkt.haslayer(RadioTap) and hasattr(pkt[RadioTap], 'dbm_antsignal'):
                signal = pkt[RadioTap].dbm_antsignal

            # Format the output so it's easy to read
            direction = "FROM Target" if src_mac == TARGET_MAC else "TO Target"
            other_mac = dst_mac if src_mac == TARGET_MAC else src_mac
            
            print(f"[QOS EVENT {direction}] Target <-> {other_mac} | Signal: {signal} dBm")

if __name__ == "__main__":
    print(f"Starting channel hopper on {IFACE}...")
    hopper_thread = threading.Thread(target=channel_hopper, daemon=True)
    hopper_thread.start()

    print(f"Listening passively for ALL QoS Null frames involving {TARGET_MAC} on {IFACE}.")
    print("Press Ctrl+C to stop.")
    
    try:
        sniff(iface=IFACE, prn=qos_null_handler, store=0)
    except PermissionError:
        print("Permission denied! Please run the script with 'sudo'.")

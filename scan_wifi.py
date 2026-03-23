import pywifi
import time

def scan_wifi():
    print("Initializing WiFi interface...")
    wifi = pywifi.PyWiFi()
    
    # Check if any interfaces are available
    if not wifi.interfaces():
        print("Error: No WiFi interfaces found!")
        return
        
    iface = wifi.interfaces()[0]  # first wireless interface
    print(f"Using interface: {iface.name()}")
    
    print("Scanning for nearby networks... (this takes a few seconds)")
    iface.scan()
    
    # Wait for the scan to complete
    time.sleep(3)  
    
    results = iface.scan_results()
    
    if not results:
        print("No networks found. Note: Sometimes root privileges (sudo) are required depending on your Linux distribution.")
        return
        
    print(f"\nFound {len(results)} networks:")
    print("-" * 55)
    print(f"{'SSID':<30} | {'Signal (dBm)':<15}")
    print("-" * 55)
    
    # Deduplicate by SSID, keeping the strongest signal
    networks = {}
    for network in results:
        ssid = network.ssid
        if not ssid:  # Skip hidden networks with empty SSIDs
            ssid = "<Hidden Network>"
            
        if ssid not in networks or network.signal > networks[ssid]:
            networks[ssid] = network.signal
            
    # Sort by signal strength (descending)
    sorted_networks = sorted(networks.items(), key=lambda x: x[1], reverse=True)
    
    for ssid, signal in sorted_networks:
        print(f"{ssid[:30]:<30} | {signal} dBm")

if __name__ == "__main__":
    scan_wifi()

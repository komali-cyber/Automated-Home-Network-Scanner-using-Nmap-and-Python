#Make sure ur VM is in Bridged Adapter network mode .


                                                                  # AUTOMATED HOME NETWORK SCANNER USING NMAP & PYTHON




import os
import sys
import json
import nmap

if os.geteuid() != 0:                                                  #Asks the user to run the script with 'sudo'
    print("[!] Please run with sudo using your virtual environment:")
    sys.exit(1)

RISKY_PORTS = {                                   #List of the ports that are insecure and can be attacked easily 
    21: "FTP (Unencrypted)",
    23: "Telnet (Unencrypted)",
    80: "HTTP (Unencrypted)",
    445: "SMB (Windows File Sharing)",
    3389: "RDP (Remote Desktop)"
}


subnet = input("Enter home subnet (e.g.,192.168.1.0/24):").strip() #Taking input from the user to know the subnet or loacl network of the user
scanner = nmap.PortScanner()   #creates nmap scanner object in python that will run the scan & show the results & store it 

# 1. DISCOVER ACTIVE DEVICES USING ARP PING (-sn -PR)
scanner.scan(hosts=subnet, arguments="-sn -PR -T4") # Runs nmap scan across every IP in subnet using ARP ping and detects active devices 
                                                    # -sn : Means no port scan ( also k/as PING SCAN ) i.e. only check which devices are active and skip port scanning for now  
                                                    # -PR : explicitly tells Nmap to force ARP Ping for host discovery 
                                                    # & Speeds up the scan so it finishes faster - -T4
active_hosts = [host for host in scanner.all_hosts() if scanner[host].state() == "up"]

# Saves MAC addresses right away before the service , version detection  overwrites the scanner object
mac_map = {
    host: scanner[host].get("addresses", {}).get("mac", "Not available")
    for host in active_hosts
}

#Saves the vendor(manufacturer) of the device by looking the first 6 characters of the MAC address . 
vendor_map = {
    host: scanner[host].get("vendor", {}).get(mac_map[host], "Unknown Vendor")
    for host in active_hosts
}

#Even with -Pn, python-nmap still overwrites the old scan data in memory when you call scanner.scan() a second time.


# 4.IDENTIFY OPEN PORTS,  && 5. IDENTIFY RUNNING SERVICES , 6. IDENTIFY OPERATING SYSTEM
if active_hosts :
  scanner.scan(hosts=" ".join(active_hosts), arguments="-Pn -sV -O -T4") #Detects  open ports &  services and version running on open ports - -sV
                                                                  # & Speeds up the scan so it finishes faster - -T4
                                                                  #-Pn - Skips host discovery
                                                                  # -O - Finds the exact operating system of the device  
json_report = {
    "report_title": f"Network Scan Report for {subnet}",
    "subnet": subnet,
    "active_devices_count": len(scanner.all_hosts()),
    "devices": []
}

for host in scanner.all_hosts():

     # 2. COLLECT IP ADDRESSES FOR ACTIVE DEVICES 
     ip_addr = host    #saves ip address of device to a variable 

     # 3.COLLECT MAC ADDRESS WHERE AVAILABLE 
     mac_addr = scanner[host].get("addresses", {}).get("mac", "Not available")   #Looks for device MAC address, if none is found , it defaults to NOT AVAILABLE .
     vendor = vendor_map.get(host, "Unknown Vendor")

     # 6. EXTRACTING OPERATING SYSTEM OF THE DEVICE
     os_name = "Unknown OS"       #Nmap starts by assuming that it doesn't know the OS , so that if it fails to guess, it just prints UNKNOWN OS , instead of giving error . 
     if "osmatch" in scanner[host] and len(scanner[host]["osmatch"]) > 0: #Before printing UNKNOWN OS , it checks once again that atleast there is one OS 
                                      # guess found by Nmap .
         os_name = scanner[host]["osmatch"][0]["name"] #If there are many guesses , then Nmap ranks them from best to worst & picks the first best one .
                                                       #In this way , it extracts the OS of the active device .

     device_data = {     
         "ip": ip_addr,
         "mac": mac_addr,
         "vendor": vendor,
         "os": os_name,
         "open_ports": []
     }


     found_ports = False   #simple flag to track whether this device has at least one open port
     for proto in scanner[host].all_protocols():  #Loops through the network protocols scanned on that device (usually tcp).
        for port in sorted(scanner[host][proto].keys()): # Gets all scanned port numbers for that protocol and sorts them from lowest to highest 
            port_info = scanner[host][proto][port]   #Grabs all details Nmap collected for that specific port.
            if port_info.get("state") == "open":
                found_ports = True
                service = port_info.get("name", "unknown") #Extracts the name of the running service 
                version = port_info.get("version", "").strip() #Extracts the software version if Nmap detected one (such as OpenSSH 8.9)
                service_desc = f"{service} {version}".strip() #Combines the service name and version into one clean label.

              # FLAGGING HIGH RISKY PORTS
                warning = RISKY_PORTS.get(port) #Checks for risky ports & flags it as RISKY in the terminal, if present .

     device_data["open_ports"].append({  #Appending ( adding without overwriting ) this data to JSON file.
                    "port": port,
                    "protocol": proto,
                    "service": service,
                    "version": version,
                    "risk_warning": warning if warning else "None"
                })

     if not found_ports:   #If a device is online (up) but has zero open ports, this adds "None found" so the report stays neat and clear.
         device_data["open_ports"].append("None found")
     
     json_report["devices"].append(device_data)



# 7.GENERATE AN AUTOMATED, CONSOLIDATED JSON AUDIT REPORT
json_file = "scan_report.json"
with open(json_file, "w", encoding="utf-8") as jf:
    json.dump(json_report, jf, indent=4)

print(f"Done. JSON audit report saved to {json_file}")

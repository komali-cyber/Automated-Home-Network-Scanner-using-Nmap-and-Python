
#Make sure that your VM is in Bridged Adapter network mode , while working on this project .

                                                                  # AUTOMATED HOME NETWORK SCANNER USING NMAP & PYTHON





import nmap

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
#Even with -Pn, python-nmap still overwrites the old scan data in memory when you call scanner.scan() a second time.

# 4.IDENTIFY OPEN PORTS,  && 5. IDENTIFY RUNNING SERVICES
if active_hosts :
  scanner.scan(hosts=" ".join(active_hosts), arguments="-Pn -sV -T4") #Detects  open ports &  services and version running on open ports - -sV
                                                                      # & Speeds up the scan so it finishes faster - -T4
                                                                      #-Pn - Skips host discovery .
                                                                     
report_lines = [f"Network Scan Report for {subnet}\n" + "=" * 40]

for host in scanner.all_hosts():

     # 2. COLLECT IP ADDRESSES FOR ACTIVE DEVICES 
     ip_addr = host    #saves ip address of device to a variable 

     # 3.COLLECT MAC ADDRESS WHERE AVAILABLE 
     mac_addr = scanner[host].get("addresses", {}).get("mac", "Not available")   #Looks for device MAC address, if none is found , it defaults to NOT AVAILABLE .

     report_lines.append(f"\nIP Address : {ip_addr}")
     report_lines.append(f"MAC Address: {mac_addr}")
     report_lines.append("Open Ports & Services:")

     found_ports = False   #simple flag to track whether this device has at least one open port
     for proto in scanner[host].all_protocols():  #Loops through the network protocols scanned on that device (usually tcp).
        for port in sorted(scanner[host][proto].keys()): # Gets all scanned port numbers for that protocol and sorts them from lowest to highest 
            port_info = scanner[host][proto][port]   #Grabs all details Nmap collected for that specific port.
            if port_info.get("state") == "open":
                found_ports = True
                service = port_info.get("name", "unknown") #Extracts the name of the running service 
                version = port_info.get("version", "").strip() #Extracts the software version if Nmap detected one (such as OpenSSH 8.9)
                service_desc = f"{service} {version}".strip() #Combines the service name and version into one clean label.
                report_lines.append(f"  - {port}/{proto}: {service_desc}")

     if not found_ports:   #If a device is online (up) but has zero open ports, this adds "None found" so the report stays neat and clear.
        report_lines.append("  - None found")


# 6.GENERATE AN AUTOMATED, CONSOLIDATED SCAN REPORT
report_file = "scan_report.txt"
with open(report_file, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines) + "\n")

print(f"Done. Report saved to {report_file}")


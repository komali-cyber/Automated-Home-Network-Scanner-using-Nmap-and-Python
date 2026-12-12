# Automated Home Network Scanner Using Nmap & Python

A lightweight Python and Nmap command-line tool built on Kali Linux to discover active devices across a home network, collect IP and MAC addresses, 
identify open ports and running services, and generate an automated, consolidated scan report.

## How It Works (6 Core Tasks)

### 1. Automated ARP Host Discovery (-sn & -PR)
* *-sn*: Skips port scanning to perform fast host discovery.
* *-PR: Explicitly tells Nmap to discover hosts only using **ARP Ping* (not standard ICMP ping requests).
* Uses the ARP protocol (maps IP address to MAC address) to prove which devices are active on the local network.
* Nmap identifies the subnet (e.g., 192.168.1.0/24) directly connected to Kali; ARP discovery is used when the target is on the same local network segment.
* Root privileges (sudo) are generally required for Nmap's raw ARP discovery.
* Nmap sends ARP requests to all possible IP addresses in the subnet (for a /24 network, there are 254 usable host addresses) as Layer 2 Ethernet broadcast frames.
* Active devices reply with their MAC address, and Nmap marks them as *up* (e.g., 192.168.1.5 is at MAC ...). Unused or offline IPs do not respond and are marked *down*.

### 2. Collecting IP Addresses
* Collects the IP addresses of all active devices discovered during Stage 1.
* Nmap identifies active devices, Python retrieves the discovered host addresses, and each IP address is stored and added to the network scan report.

### 3. Collecting MAC (Media Access Control) Addresses
* During ARP discovery, devices on the local network respond with their hardware MAC addresses.
* Python retrieves the MAC address from Nmap's results; if an address is unavailable (such as for the scanning host itself), the program cleanly displays Not available.

### 4. Port Scanning & 5. Identifying Services and Versions (-Pn & -sV)
* *-Pn*: Skips host discovery (already completed in Stage 1) so all active targets remain intact.
* *-sV*: Scans the top 1,000 most common TCP ports and probes open ports to identify running services and software versions.
* *Port Scanning:* Nmap checks the selected ports on each active device, identifies their states (open, closed, filtered), and Python retrieves the open port numbers.
* *Service & Version Detection:* Nmap sends service probes to open ports to fingerprint the running application and version (e.g., http, domain, mysql), and Python extracts the service name and version for the report.

### 6. Automated Network Report Generation
* Compiles all collected information (IP addresses, MAC addresses, open ports, and running services/versions) into a single, organized text report (scan_report.txt).

---

## Installation & Setup

1. *Clone the repository:*
   ```bash
   git clone https://github.com
   cd Automated-Home-Network-Scanner-using-Nmap-and-Python
   ```
   

2. *Create and activate a virtual environment:*
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   

3. *Install dependencies:*
   ```bash
   pip install -r requirements.txt
   # or install the library directly :
   pip install python-nmap
   ```
   

## Usage

Run the script with root privileges (`sudo`) using your virtual environment's Python interpreter so Nmap can send raw ARP packets:

```bash
sudo ./venv/bin/python3 home_scanner.py
```

Enter your local subnet when prompted (e.g., 192.168.0.0/24). Once complete, view the generated report:

```bash
cat scan_report.txt
```

## Sample Output (Actual output from Kali Linux ) , but changed IP addresses & MAC addresses

```text
Network Scan Report for 192.168.0.0/24
========================================

IP Address : 192.168.0.5
MAC Address: XX:XX:XX:XX:XX:01
Open Ports & Services:
  - 53/tcp: domain
  - 80/tcp: http
  - 443/tcp: https

IP Address : 192.168.0.21
MAC Address: XX:XX:XX:98:BE:D5
Open Ports & Services:
  - 3306/tcp: mysql

IP Address : 192.168.0.8
MAC Address: Not available
Open Ports & Services:
  - None found
```

## Disclaimer
This tool is intended strictly for educational purposes and authorized scanning of networks only.

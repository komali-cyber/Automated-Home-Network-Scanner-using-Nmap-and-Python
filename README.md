# Automated Home Network Scanner Using Nmap & Python

A  Python and Nmap command-line tool built on Kali Linux to discover active devices across a home network, collects MAC addresses & MAC vendor lookup, 
identify open ports , running services & operating system, and generate an automated, consolidated scan report (in JSON format).

## How It Works (5 Core Tasks)

### 1. Automated ARP Host Discovery (-sn & -PR)
* *-sn*: Skips port scanning to perform fast host discovery.
* *-PR: Explicitly tells Nmap to discover hosts only using **ARP Ping* (not standard ICMP ping requests).
* Uses the ARP protocol (maps IP address to MAC address) to prove which devices are active on the local network.
* Nmap identifies the subnet (e.g., 192.168.1.0/24) directly connected to Kali; ARP discovery is used when the target is on the same local network segment.
* Root privileges (sudo) are generally required for Nmap's raw ARP discovery.
* Nmap sends ARP requests to all possible IP addresses in the subnet (for a /24 network, there are 254 usable host addresses) as Layer 2 Ethernet broadcast frames.
* Active devices reply with their MAC address, and Nmap marks them as *up* (e.g., 192.168.1.5 is at MAC ...). Unused or offline IPs do not respond and are marked *down*.

### - Collecting MAC(Media Access Control) Addresses and MAC Vendor ( Manufacturer ) lookup
* During ARP discovery, devices on the local network respond with their MAC addresses. Nmap collects the available MAC information. Python retrieves the MAC address from Nmap's results.
* The first 6 hex characters (3 bytes, e.g., DC:A6:32) are called the OUI (Organizationally Unique Identifier), which the IEEE assigns to specific hardware manufacturers. Nmap looks up those first 6 characters in its built-in local database file (/usr/share/nmap/nmap-mac-prefixes on Kali Linux).
* If the address is unavailable, the program displays Not available.

### 2. Port scanning  &  OS Fingerprinting (-O)
* .Identifies open ports on the active devices in your local network by default : After discovering active devices, we pass their IP addresses to the port-scanning stage . Nmap checks the selected TCP ports & it identifies their states. Python retrieves the port information from Nmap's scan results.
* *OS Fingerprinting:* Finds/extracts the exact OS of the target device - Nmap sends specially crafted TCP/UDP packets & analyzes the responses ( like default TTL values , TCP window sizes , etc ) to identify the OS.

### 3. Identifies services & versions running on open ports using (Service version enumeration) :
* *-Pn*: Skips host discovery (already completed in Stage 1) so all active targets remain intact.
* *-sV*: Scans the top 1,000 most common TCP ports and probes open ports to identify running services and software versions.
* *Service & Version Detection:* Nmap identifies open ports. It sends service-detection probes & it analyzes the responses and compares it against a database of thousands of known service signatures. It attempts to identify the service name and version. Python extracts the information and adds it to the report.

### 4. Flagging High-Risk ports
* Once an open port is found, ur script automatically checks it against a defined dictionary (RISKY_PORTS), flags it as RISKY in terminal, if it has an insecure service exposed.

### 5. Automated Network Report Generation (JSON Audit Report)
* Compiles all collected information and stores it as a clean, structured JSON file at end of scan, to review these findings later.
JSON audit report is an audit record ,  that uses nested key-value pairs and arrays to keep findings, timestamps, and metadata structured.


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
cat scan_report.json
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

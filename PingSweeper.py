# Python Ping Sweeper
import os
import platform
import time
import socket
import subprocess
import ipaddress
import re
import requests
import json

CONFIG_FILE = "pconfig.txt"
LOG_DIR = "ip logs"

banner = """
  _____ _                _____                               __   ___  
 |  __ (_)              / ____|                             /_ | / _ \ 
 | |__) | _ __   __ _  | (_____      _____  ___ _ __   __   _| || | | |
 |  ___/ | '_ \ / _` |  \___ \ \ /\ / / _ \/ _ \ '_ \  \ \ / / || | | |
 | |   | | | | | (_| |  ____) \ V  V /  __/  __/ |_) |  \ V /| || |_| |
 |_|   |_|_| |_|\__, | |_____/ \_/\_/ \___|\___| .__/    \_/ |_(_)___/ 
                 __/ |                         | |                     
                |___/                          |_|                     

By Atay H
"""
line = """
========================================================================
"""

# -------------------- Settings --------------------
settings = {
    "continuous_mode": False,
    "export_logs": False,
    "server_reporting": False,
    "api_route": "example.com/v1/route",
    "secret_key": "apikey"
}

def _cast_from_string(default_value, raw):
    if isinstance(default_value, bool):
        return raw.strip().lower() == "true"
    return raw

def save_config():
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        f.write("# pconfig.txt - Ping Sweeper configuration\n")
        f.write("# continuous_mode: loop sweeps (True/False)\n")
        f.write("# export_logs: write results to 'ip logs' after each sweep (True/False)\n")
        f.write("# server_reporting: send scan results to API endpoint (True/False)\n")
        f.write("# api_route: API endpoint URL for server reporting\n")
        f.write("# secret_key: API authentication key\n\n")
        for key, value in settings.items():
            f.write(f"{key}={value}\n")

def load_config():
    if not os.path.exists(CONFIG_FILE):
        print("[*] Config file not found. Creating default pconfig.txt...")
        save_config()
        return
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                key, value = ln.split("=", 1)
                if key in settings:
                    settings[key] = _cast_from_string(settings[key], value)
    except Exception as e:
        print(f"[!] Failed to read config file: {e}")

def toggle_setting(option):
    if not isinstance(settings.get(option), bool):
        print(f"[!] '{option}' is not a toggleable boolean setting.")
        return
    settings[option] = not settings[option]
    print(f"[+] {option.replace('_', ' ').title()} set to {settings[option]}")
    save_config()

# -------------------- OS Helpers --------------------
def print_os():
    current_os = platform.system().lower()
    print(f"[+] Detected OS: {current_os}")

def get_os():
    return platform.system().lower()

# -------------------- Input Helpers --------------------
def get_base_ip():
    ip = input("[+] Enter the Host IP Address:\t").strip()
    print("[+] Starting Ping Sweeper on " + ip)
    dot = ip.rfind(".")
    return ip[:dot + 1]

# -------------------- Logging --------------------
def ensure_log_dir():
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
    except Exception as e:
        print(f"[!] Could not create log directory '{LOG_DIR}': {e}")

def export_sweep_log(mode_desc, targets_results):
    if not settings.get("export_logs", False):
        return
    ensure_log_dir()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    datestamp = time.strftime("%Y%m%d-%H%M%S")
    filename = f"{datestamp}_iplog.txt"
    path = os.path.join(LOG_DIR, filename)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# Timestamp: {timestamp}\n")
            f.write(f"# Mode: {mode_desc}\n")
            f.write("# ----------------------------------------\n")
            for result in targets_results:
                if isinstance(result, dict):
                    f.write(result["message"] + "\n")
                else:
                    f.write(result + "\n")
        print(f"[+] Log saved to: {path}")
    except Exception as e:
        print(f"[!] Failed to write log: {e}")

def send_results_to_api(targets_results):
    """Send scan results to the configured API endpoint."""
    if not settings.get("server_reporting", False):
        return
    
    api_route = settings.get("api_route", "")
    secret_key = settings.get("secret_key", "")
    
    if not api_route:
        print("[!] API route not configured. Skipping server reporting.")
        return
    
    if not secret_key:
        print("[!] Secret key not configured. Skipping server reporting.")
        return
    
    try:
        for result in targets_results:
            if isinstance(result, dict):
                data = {
                    "ip_address": result["host"],
                    "status": result["status"],
                    "response_time": result["response_time"]
                }
                
                headers = {
                    'Content-Type': 'application/json',
                    'X-API-Key': secret_key
                }
                
                response = requests.post(
                    api_route,
                    headers=headers,
                    data=json.dumps(data),
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"[+] Sent {result['host']} result to API")
                else:
                    print(f"[!] Failed to send {result['host']} to API: {response.status_code}")
                    
    except requests.exceptions.RequestException as e:
        print(f"[!] API request failed: {e}")
    except Exception as e:
        print(f"[!] Error sending results to API: {e}")

# -------------------- Pinging --------------------
def ping_host(host, ping_cmd):
    start_time = time.time()
    response = os.system(ping_cmd.format(host))
    end_time = time.time()
    response_time = int((end_time - start_time) * 1000)  # Convert to milliseconds
    status = "up" if response == 0 else "down"
    msg = f"{host} is {status}"
    print(msg)
    return {"host": host, "status": status, "response_time": response_time, "message": msg}

def sweep_range(base_ip, ping_cmd):
    while True:
        results = []
        for i in range(1, 255):
            host = base_ip + str(i)
            results.append(ping_host(host, ping_cmd))
        export_sweep_log(f"Range {base_ip}1-254", results)
        send_results_to_api(results)
        if not settings["continuous_mode"]:
            break
        print("[*] Restarting range sweep...\n")
        time.sleep(2)

def sweep_file(filename, ping_cmd):
    while True:
        results = []
        try:
            with open(filename, "r", encoding="utf-8") as f:
                for line in f:
                    host = line.strip()
                    if host:
                        results.append(ping_host(host, ping_cmd))
        except FileNotFoundError:
            print(f"[!] File {filename} not found!")
        export_sweep_log(f"File {filename}", results)
        send_results_to_api(results)
        if not settings["continuous_mode"]:
            break
        print("[*] Restarting file sweep...\n")
        time.sleep(2)

def sweep_cidr(cidr, ping_cmd):
    """Sweep all hosts in a CIDR (auto-detected network)."""
    net = ipaddress.ip_network(cidr, strict=False)
    hosts = list(net.hosts())
    while True:
        results = []
        print(f"[+] Auto-scan: {cidr} ({len(hosts)} hosts)")
        for ip in hosts:
            results.append(ping_host(str(ip), ping_cmd))
        export_sweep_log(f"Auto CIDR {cidr}", results)
        send_results_to_api(results)
        if not settings["continuous_mode"]:
            break
        print("[*] Restarting auto-scan...\n")
        time.sleep(2)

# -------------------- Network Detection --------------------
def _run_cmd(cmd):
    try:
        out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
        return out
    except Exception:
        return ""

def _get_default_local_ip():
    # UDP trick: no traffic actually sent, but the OS picks a route
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return ""
    finally:
        s.close()

def detect_current_cidr():
    """
    Return a CIDR string like '192.168.1.0/24' for the active interface.
    Tries platform-specific commands. Falls back to /24 if mask not found.
    """
    osname = get_os()
    local_ip = _get_default_local_ip()
    if not local_ip or local_ip.startswith("127.") or local_ip.startswith("169.254."):
        print("[!] Could not determine local IP automatically.")
        return ""

    # Windows: parse ipconfig to find the matching adapter and mask
    if "windows" in osname:
        ipcfg = _run_cmd("ipconfig")
        # Find the section containing our IPv4
        # IPv4 Address. . . . . . . . . . . : 192.168.1.23
        # Subnet Mask . . . . . . . . . . . : 255.255.255.0
        pattern = re.compile(r"IPv4 Address[^\:]*:\s*(?P<ip>\d+\.\d+\.\d+\.\d+)\s*[\r\n]+(?:.*\r?\n)*?\s*Subnet Mask[^\:]*:\s*(?P<mask>\d+\.\d+\.\d+\.\d+)", re.IGNORECASE)
        for m in pattern.finditer(ipcfg):
            if m.group("ip") == local_ip:
                mask = m.group("mask")
                try:
                    # compute CIDR prefix from mask
                    prefix = ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen
                    net = ipaddress.ip_network(f"{local_ip}/{prefix}", strict=False)
                    return str(net)
                except Exception:
                    pass
        # Fallback /24
        print("[*] Falling back to /24 for Windows.")
        return str(ipaddress.ip_network(f"{local_ip}/24", strict=False))

    # Linux first try 'ip route' to get interface, then 'ip addr' for CIDR
    if "linux" in osname:
        route = _run_cmd("ip route get 8.8.8.8")
        m = re.search(r"dev\s+(\S+)\s+src\s+(\d+\.\d+\.\d+\.\d+)", route)
        if m:
            iface = m.group(1)
            addr = _run_cmd(f"ip -o -f inet addr show dev {iface}")
            m2 = re.search(r"inet\s+(\d+\.\d+\.\d+\.\d+/\d+)", addr)
            if m2:
                return m2.group(1)
        # fallback to ifconfig-style parse
        ifcfg = _run_cmd("ifconfig")
        cidr = _parse_ifconfig_for_ip_cidr(ifcfg, local_ip)
        if cidr:
            return cidr
        print("[*] Falling back to /24 for Linux.")
        return str(ipaddress.ip_network(f"{local_ip}/24", strict=False))

    # macOS (Darwin): use ifconfig
    if "darwin" in osname or "mac" in osname:
        ifcfg = _run_cmd("ifconfig")
        cidr = _parse_ifconfig_for_ip_cidr(ifcfg, local_ip)
        if cidr:
            return cidr
        print("[*] Falling back to /24 for macOS.")
        return str(ipaddress.ip_network(f"{local_ip}/24", strict=False))

    # Unknown OS fallback
    return str(ipaddress.ip_network(f"{local_ip}/24", strict=False))

def _parse_ifconfig_for_ip_cidr(text, local_ip):
    """
    Parse ifconfig output to find netmask for the given local_ip.
    Linux ifconfig shows 'Mask:255.255.255.0' or 'netmask 0xffffff00', macOS uses hex netmask.
    """
    # Split by interface blocks
    blocks = re.split(r"\n(?=\S)", text)
    for blk in blocks:
        if local_ip in blk:
            # Try dotted mask
            m = re.search(r"(?:Mask:|netmask\s+)(\d+\.\d+\.\d+\.\d+)", blk, re.IGNORECASE)
            if m:
                mask = m.group(1)
                try:
                    prefix = ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen
                    net = ipaddress.ip_network(f"{local_ip}/{prefix}", strict=False)
                    return str(net)
                except Exception:
                    pass
            # Try hex mask (macOS form like 0xffffff00)
            mh = re.search(r"netmask\s+0x([0-9a-fA-F]{8})", blk)
            if mh:
                hexmask = mh.group(1)
                mask_parts = [str(int(hexmask[i:i+2], 16)) for i in range(0, 8, 2)]
                mask = ".".join(mask_parts)
                try:
                    prefix = ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen
                    net = ipaddress.ip_network(f"{local_ip}/{prefix}", strict=False)
                    return str(net)
                except Exception:
                    pass
    return ""

# -------------------- Settings Menu --------------------
def settings_menu():
    while True:
        print("\n==== Settings Menu ====")
        for i, (key, value) in enumerate(settings.items(), start=1):
            print(f"{i}) {key.replace('_', ' ').title()} : {value}")
        print("x) Exit settings\n")

        choice = input("[+] Select an option number to toggle (or x to exit): ").strip().lower()
        if choice == "x":
            break
        try:
            idx = int(choice)
            key = list(settings.keys())[idx - 1]
            toggle_setting(key)
        except (ValueError, IndexError):
            print("[!] Invalid option. Try again.")

# -------------------- Main --------------------
def main():
    print(banner)
    print(line)

    load_config()
    print_os()

    while True:
        print("""\nSelect an option:
    1) Ping sweep a range
    2) Ping sweep from a txt file
    3) Auto-scan current network
    s) Settings
    q) Quit
    """)

        choice = input("\n[+] Enter choice: ").strip().lower()

        current_os = get_os()
        if "windows" in current_os:
            ping_cmd = "ping -n 1 -w 1000 {} >nul"
        else:
            ping_cmd = "ping -c 1 -W 1 {} >/dev/null 2>&1"

        if choice == "1":
            base_ip = get_base_ip()
            sweep_range(base_ip, ping_cmd)
        elif choice == "2":
            filename = input("[+] Enter the filename: ")
            sweep_file(filename, ping_cmd)
        elif choice == "3":
            cidr = detect_current_cidr()
            if not cidr:
                print("[!] Could not auto-detect network.")
            else:
                print(f"[+] Detected network: {cidr}")
                sweep_cidr(cidr, ping_cmd)
        elif choice == "s":
            settings_menu()
        elif choice == "q":
            print("[+] Exiting. Goodbye!")
            break
        else:
            print("[!] Invalid choice. Try again.")

if __name__ == "__main__":
    main()

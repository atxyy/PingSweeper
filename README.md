# PingSweeper

A Python-based network ping sweeper tool that allows you to scan IP ranges, individual hosts from files, or automatically detect and scan your current network.

## Features

- **Range Scanning**: Ping sweep a specified IP range (e.g., 192.168.1.1-254)
- **File-based Scanning**: Ping hosts listed in a text file
- **Auto Network Detection**: Automatically detect your current network and scan it
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Continuous Mode**: Option to continuously loop scans
- **Logging**: Export scan results to timestamped log files
- **Settings Management**: Toggle various options through an interactive menu

## Requirements

- Python 3.6+
- Network connectivity
- Appropriate permissions to send ping packets

## Installation

1. Clone or download the PingSweeper files
2. Ensure Python is installed on your system
3. No additional dependencies required (uses only standard library modules)

## Usage

### Running PingSweeper

```bash
python PingSweeper.py
```

### Main Menu Options

1. **Ping sweep a range** - Enter a base IP address to scan the entire /24 subnet
2. **Ping sweep from a txt file** - Scan IP addresses listed in a text file
3. **Auto-scan current network** - Automatically detect and scan your current network
4. **Settings** - Configure various options
5. **Quit** - Exit the program

### Example Usage

#### Range Scanning

```
[+] Enter the Host IP Address: 192.168.1.1
[+] Starting Ping Sweeper on 192.168.1.1
192.168.1.1 is up
192.168.1.2 is down
...
```

#### File-based Scanning

Create a text file (e.g., `ips.txt`) with one IP address per line:

```
192.168.1.1
192.168.1.100
10.0.0.1
```

Then select option 2 and enter the filename.

#### Auto Network Detection

Select option 3 to automatically detect your current network. The tool will:

- Determine your local IP address
- Detect the subnet mask
- Calculate the appropriate CIDR range
- Scan all hosts in that range

## Configuration

### Settings Menu

Access the settings menu by selecting option 's' from the main menu. Available settings:

- **Continuous Mode**: Loop sweeps continuously (True/False)
- **Export Logs**: Write results to log files after each sweep (True/False)

### Configuration File

Settings are stored in `pconfig.txt`:

```
# pconfig.txt - Ping Sweeper configuration
# continuous_mode: loop sweeps (True/False)
# export_logs: write results to 'ip logs' after each sweep (True/False)

continuous_mode=False
export_logs=True
```

## Logging

When export_logs is enabled, scan results are saved to the `ip logs/` directory with timestamped filenames:

```
ip logs/
├── 20250907-211003_iplog.txt
├── 20250907-211101_iplog.txt
└── 20250907-211607_iplog.txt
```

Log files contain:

- Timestamp of the scan
- Scan mode (Range, File, or Auto CIDR)
- Results for each pinged host

## How It Works

### Core Components

#### 1. Settings Management

- `settings` dictionary stores configuration options
- `load_config()` reads settings from `pconfig.txt`
- `save_config()` writes settings back to file
- `toggle_setting()` allows interactive toggling of boolean options

#### 2. Network Detection

- `detect_current_cidr()` automatically determines your network range
- Uses platform-specific commands:
  - **Windows**: `ipconfig` to parse IPv4 and subnet mask
  - **Linux**: `ip route` and `ip addr` commands
  - **macOS**: `ifconfig` output parsing
- Falls back to /24 subnet if detection fails

#### 3. Ping Operations

- `ping_host()` executes ping commands and interprets results
- Uses OS-appropriate ping commands:
  - **Windows**: `ping -n 1 -w 1000 {host} >nul`
  - **Unix/Linux/macOS**: `ping -c 1 -W 1 {host} >/dev/null 2>&1`
- Returns structured data with host, status, and response time

#### 4. Sweep Functions

- `sweep_range()`: Scans IP range 1-254 for given base IP
- `sweep_file()`: Reads IPs from text file and pings each
- `sweep_cidr()`: Scans all hosts in a CIDR network range

#### 5. Logging System

- `export_sweep_log()`: Writes scan results to timestamped files
- `ensure_log_dir()`: Creates log directory if it doesn't exist
- Logs include scan metadata and individual host results

### Platform Compatibility

The tool automatically detects the operating system and uses appropriate commands:

- **Windows**: Uses `ipconfig` for network detection and `ping -n` for pings
- **Linux**: Uses `ip` commands for network detection and `ping -c` for pings
- **macOS**: Uses `ifconfig` for network detection and `ping -c` for pings

### Network Detection Algorithm

1. **Get Local IP**: Uses UDP socket trick to determine default route IP
2. **Parse Network Info**: Platform-specific parsing of network configuration
3. **Calculate CIDR**: Converts subnet mask to CIDR notation
4. **Validate**: Ensures detected network is valid and not loopback/APIPA

### Error Handling

- File operations include try/catch blocks
- Network detection has fallback mechanisms
- Invalid user input is handled gracefully
- Missing files are reported with helpful messages

## File Structure

```
PingSweeper/
├── PingSweeper.py          # Main application
├── pconfig.txt             # Configuration file
├── ips.txt                 # Example IP list file
└── ip logs/                # Log output directory
    ├── 20250907-211003_iplog.txt
    └── ...
```

## Troubleshooting

### Common Issues

1. **Permission Denied**: Ensure you have network privileges to send ping packets
2. **File Not Found**: Check that IP list files exist and are readable
3. **Network Detection Failed**: The tool will fall back to /24 subnet
4. **No Hosts Found**: Verify IP addresses are valid and reachable

### Debug Tips

- Check the log files for detailed scan results
- Verify network connectivity before scanning
- Use continuous mode to monitor network changes over time
- Test with known working IP addresses first

## License

Created by Atay H

## Contributing

This is a standalone tool. For modifications or improvements, edit the source code directly.

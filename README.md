# PingSweeper

A Python-based network ping sweeper tool that allows you to scan IP ranges, individual hosts from files, or automatically detect and scan your current network.

## Features

- **Range Scanning**: Ping sweep a specified IP range (e.g., 192.168.1.1-254)
- **File-based Scanning**: Ping hosts listed in a text file
- **Auto Network Detection**: Automatically detect your current network and scan it
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Continuous Mode**: Option to continuously loop scans
- **Logging**: Export scan results to timestamped log files
- **Server Reporting**: Send scan results to remote API endpoints with authentication
- **Premade Server**: Ready-to-use server at [ipsweeperfront.vercel.app](https://ipsweeperfront.vercel.app) with web dashboard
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
- **Server Reporting**: Send scan results to API endpoint (True/False)

### Configuration File

Settings are stored in `pconfig.txt`:

```
# pconfig.txt - Ping Sweeper configuration
# continuous_mode: loop sweeps (True/False)
# export_logs: write results to 'ip logs' after each sweep (True/False)
# server_reporting: send scan results to API endpoint (True/False)
# api_route: API endpoint URL for server reporting
# secret_key: API authentication key

continuous_mode=False
export_logs=True
server_reporting=False
api_route=http://localhost:3000/api/ipin
secret_key=apikey
```

## Server Reporting

PingSweeper can automatically send scan results to a remote API endpoint for centralized monitoring and analysis.

### How Server Reporting Works

When server reporting is enabled, after each scan completes, the tool sends individual ping results to your configured API endpoint via HTTP POST requests.

#### API Request Format

Each ping result is sent as a separate POST request with the following JSON payload:

```json
{
  "ip_address": "192.168.1.1",
  "status": "up",
  "response_time": 45
}
```

#### Request Headers

- `Content-Type: application/json`
- `X-API-Key: [your_secret_key]`

#### Configuration

1. **Enable Server Reporting**: Set `server_reporting=True` in `pconfig.txt` or use the settings menu
2. **Configure API Endpoint**: Set `api_route` to your API URL (e.g., `http://localhost:3000/api/ipin`)
3. **Set Authentication Key**: Configure `secret_key` with your API authentication token from the server

### 🚀 **Premade Server/Endpoint Available!**

**Ready-to-use server**: [ipsweeperfront.vercel.app](https://ipsweeperfront.vercel.app)

This premade server provides:

- **Complete API endpoint** for receiving ping results
- **Web dashboard** to view scan results in real-time
- **Authentication system** with API keys
- **Data persistence** to store and track network scans
- **No setup required** - just update your `api_route` in `pconfig.txt`

To use the premade server:

1. Visit [ipsweeperfront.vercel.app](https://ipsweeperfront.vercel.app) to get your API key
2. Set `api_route=https://ipsweeperfront.vercel.app/api/ipin` in your `pconfig.txt`
3. Set `secret_key` to the API key from the website
4. Enable `server_reporting=True` and start scanning!

#### Example API Endpoint

Your API endpoint should accept POST requests and handle the JSON payload. Example Node.js/Express endpoint:

```javascript
app.post("/api/ipin", (req, res) => {
  const { ip_address, status, response_time } = req.body;
  const apiKey = req.headers["x-api-key"];

  // Validate API key
  if (apiKey !== "your_expected_key") {
    return res.status(401).json({ error: "Unauthorized" });
  }

  // Process the ping result
  console.log(`IP: ${ip_address}, Status: ${status}, Time: ${response_time}ms`);

  res.status(200).json({ success: true });
});
```

#### Error Handling

- If the API route is not configured, server reporting is skipped
- If the secret key is not configured, server reporting is skipped
- Network errors are logged but don't stop the scanning process
- HTTP errors (non-200 responses) are logged for each failed request

#### When Results Are Sent

Server reporting occurs after each complete scan:

- **Range Scans**: After scanning all 254 IPs in the range
- **File Scans**: After pinging all IPs in the file
- **Auto Scans**: After scanning all hosts in the detected network

Results are sent individually for each pinged host, allowing your API to process them in real-time.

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

Created by Atay Hassan

## Contributing

This is a standalone tool. For modifications or improvements, edit the source code directly.

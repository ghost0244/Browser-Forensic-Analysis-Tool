# Browser Forensics Automation Tool

A comprehensive Python tool for extracting and analyzing browser artifacts from Chrome, Edge (Chromium), and Firefox browsers.

## Features

- **Multi-Browser Support**: Extract artifacts from Chrome, Edge (Chromium), and Firefox
- **Comprehensive Artifact Collection**:
  - Browsing history
  - Cookies
  - Saved passwords/logins
  - Download history
  - Installed extensions
- **Locked Database Handling**: Automatically copies locked databases before reading
- **Unified Schema**: Normalizes all artifacts into a consistent data structure
- **Multiple Export Formats**: JSON and HTML reports (using Jinja2 templates)
- **Password Decryption**: Optional platform-specific password decryption (Windows, Linux, macOS)
- **Modular Architecture**: Clean separation of collectors, utilities, and reporting

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) For password decryption on Windows:
```bash
pip install pywin32
```

## Usage

### Basic Usage

Extract artifacts from all browsers:
```bash
python -m browser_forensics.cli --output report
```

This will generate:
- `report.json` - JSON export of all artifacts
- `report.html` - HTML report with visualizations

### Extract from Specific Browser

```bash
# Chrome only
python -m browser_forensics.cli --browser chrome --output chrome_report

# Edge only
python -m browser_forensics.cli --browser edge --output edge_report

# Firefox only
python -m browser_forensics.cli --browser firefox --output firefox_report
```

### Password Decryption

**Encrypted passwords are always collected** and included in the output (as base64-encoded strings in JSON). To also decrypt passwords, use the `--decrypt` flag (requires platform-specific dependencies):
```bash
python -m browser_forensics.cli --decrypt --output report
```

**Note**: Password decryption requires:
- **Windows**: `pywin32` package
- **Linux**: `python-keyring` and libsecret
- **macOS**: `pyobjc-framework-Security`

Even without the `--decrypt` flag, encrypted passwords are available in:
- **JSON output**: `password_encrypted` field (base64-encoded)
- **HTML report**: "Password (Encrypted)" column

### Export Options

Export only JSON:
```bash
python -m browser_forensics.cli --json-only --output report
```

Export only HTML:
```bash
python -m browser_forensics.cli --html-only --output report
```

### Verbose Logging

Enable detailed logging:
```bash
python -m browser_forensics.cli --verbose --output report
```

## Project Structure

```
browser_forensics/
├── __init__.py
├── cli.py                 # Command-line interface
├── collectors/            # Browser-specific collectors
│   ├── __init__.py
│   ├── base.py           # Base collector class
│   ├── chrome.py         # Chrome collector
│   ├── edge.py           # Edge collector
│   └── firefox.py        # Firefox collector
├── reporter/              # Reporting modules
│   ├── __init__.py
│   ├── json_reporter.py  # JSON export
│   └── html_reporter.py  # HTML report generation
└── utils/                 # Utility modules
    ├── __init__.py
    ├── db_handler.py     # Database copying utilities
    ├── decrypt.py        # Password decryption
    ├── paths.py          # Browser profile path detection
    └── schema.py         # Unified data schema
```

## Browser Profile Locations

The tool automatically detects browser profiles in standard locations:

### Chrome
- **Windows**: `%LOCALAPPDATA%\Google\Chrome\User Data`
- **macOS**: `~/Library/Application Support/Google/Chrome`
- **Linux**: `~/.config/google-chrome`

### Edge (Chromium)
- **Windows**: `%LOCALAPPDATA%\Microsoft\Edge\User Data`
- **macOS**: `~/Library/Application Support/Microsoft Edge`
- **Linux**: `~/.config/microsoft-edge`

### Firefox
- **Windows**: `%APPDATA%\Mozilla\Firefox\Profiles`
- **macOS**: `~/Library/Application Support/Firefox/Profiles`
- **Linux**: `~/.mozilla/firefox`

## Output Schema

All artifacts are normalized into a unified schema:

- **HistoryEntry**: URL, title, visit count, last visit time
- **CookieEntry**: Name, value, domain, path, expiration, security flags
- **LoginEntry**: Origin URL, username, password (if decrypted), password_encrypted (base64, always available), timestamps
- **DownloadEntry**: URL, file path, size, timestamps, state
- **ExtensionEntry**: ID, name, version, description, enabled status, install date

## Security Considerations

- This tool reads browser data from local profile directories
- Password decryption requires appropriate permissions and dependencies
- The tool copies locked databases to temporary locations for reading
- Temporary files are cleaned up after processing
- Use responsibly and only on systems you own or have permission to analyze

## Limitations

- Password decryption may not work on all platforms without additional setup
- Some browsers may lock databases while running (tool handles this automatically)
- Extension data collection may be limited based on browser implementation
- Firefox password decryption requires additional setup on Linux/macOS

## License

This tool is provided as-is for educational and authorized forensic purposes.

## Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guidelines
- Error handling is comprehensive
- Documentation is updated
- Tests are added for new features

## Disclaimer

This tool is intended for legitimate forensic analysis, security research, and authorized investigations only. Users are responsible for ensuring they have proper authorization before using this tool on any system.


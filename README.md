# SSAI Automation Framework

Production-ready automation framework for testing Server-Side Ad Insertion (SSAI) and ad beacon delivery across Web, FireTV, and Roku platforms.

## Overview

This framework automates end-to-end validation of SSAI workflows by:
- Launching streaming applications on target devices
- Loading video streams with embedded ads
- Capturing and validating ad beacons (impressions, quartile events, completions)
- Verifying manifest and ad configuration integrity

## Setup & Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ssai-automation-framework
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your environment:
```bash
cp config/environments.yaml.example config/environments.yaml
cp config/devices.yaml.example config/devices.yaml
```

4. Edit configuration files with your device IPs and environment URLs

## Project Structure

```
ssai-automation-framework/
├── automation_core/           # Core orchestration logic
│   ├── orchestrator.py       # Main test orchestrator
│   └── device_manager.py     # Device lifecycle management
├── config/                   # Configuration files
│   ├── loader.py            # Config loader
│   ├── environments.yaml     # Environment settings (qa, staging, prod)
│   └── devices.yaml         # Device configurations
├── platforms/               # Platform-specific implementations
│   ├── roku/               # Roku platform module
│   │   ├── roku_client.py     # Roku API client
│   │   ├── roku_logs.py       # Log capture from Roku
│   │   └── roku_platform.py   # Roku test platform
│   └── web/                # Web platform module
│       └── player.py       # Web player controller
├── runners/                # Test execution
│   └── pytest_runner.py    # Pytest integration
├── test_definitions/       # Test scenarios
│   └── happy_paths/
│       └── test.yaml      # Test case definitions
├── test_generation/        # Test scenario generation
│   └── scenario_builder.py # Build test scenarios from YAML
└── validation/             # Validation modules
    ├── beacon_validator.py # Validate ad beacons
    └── manifest_validator.py # Validate ad manifests
```

## Usage

### Basic Example: Testing Roku SSAI

```python
from platforms.roku.roku_platform import RokuPlatform
from validation.beacon_validator import BeaconValidator

# Initialize platform
roku_ip = "192.168.1.15"
app_id = "12345"
platform = RokuPlatform(roku_ip)

# Start application session
platform.start_session(app_id)

# Load and play stream
platform.load_stream()
platform.wait_until_playing(timeout=20)

# Capture ad beacons
events = platform.capture_beacons()

# Validate beacon sequence
expected = ["impression", "first_quartile", "midpoint", "complete"]
BeaconValidator().validate(events, expected)
```

### Running Tests

```bash
# Run all tests with pytest
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest runners/pytest_runner.py -v

# Run in parallel (using pytest-xdist)
pytest -n auto

# Run only web tests
pytest -m web -v

# Run with detailed output and live prints
pytest runners/test_ssai.py -v -s
```

### Web Platform Example

```python
from playwright.sync_api import sync_playwright
from platforms.web.player import WebPlatform
from validation.beacon_validator import BeaconValidator
from validation.manifest_validator import ManifestValidator
from automation_core.orchestrator import Orchestrator

# Setup browser and platform
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    # Create platform with network/console capture
    platform = WebPlatform(page)
    
    # Optionally inject fake beacons for testing
    platform.inject_fake_beacon()
    
    # Define test scenario
    scenario = {
        "stream": {"url": "http://localhost:8000/master.m3u8"},
        "validations": {
            "manifest": True,
            "beacons": {"expected": ["midpoint", "complete"]}
        }
    }
    
    # Execute orchestrated test
    validators = {
        "manifest": ManifestValidator(),
        "beacon": BeaconValidator()
    }
    orchestrator = Orchestrator(platform, validators)
    results = orchestrator.execute(scenario)
    
    # Access detailed metrics
    print("Beacons captured:", results["beacons"])
    print("Startup time:", results["startup_time"], "seconds")
    print("Current player state:", results["player_state"])
    print("Errors encountered:", results["errors"])
    
    browser.close()
```

## API Documentation

### Orchestrator
- **`__init__(platform, validators)`** — Initialize orchestrator with target platform and validators
- **`execute(scenario)`** — Execute a test scenario with stream URL and validation rules
  - Returns `dict` with collected metrics, beacons, errors, and player state
  - Handles both manifest and beacon validation automatically

### DeviceManager
- **`start_web(headless=True)`** — Launch browser and create Playwright session
- **`stop_web(pw, browser)`** — Clean up browser resources

### WebPlatform
Comprehensive web-based SSAI testing with automatic network and console capture.

**Network Capture:**
- **`_on_request(request)`** — Intercepts HTTP requests and categorizes (manifests, ads, beacons, segments)
- **`_on_response(response)`** — Captures HTTP errors (status >= 400)
- **`_on_console(msg)`** — Captures console errors from page

**Playback Control:**
- **`load_stream(url)`** — Navigates to URL and records start time
- **`wait_until_playing(timeout=20)`** — Waits for video playback to begin
- **`inject_fake_beacon()`** — Injects JavaScript to simulate SSAI beacons locally (testing utility)

**Metrics & Results:**
- **`get_player_state()`** — Returns current video player state (currentTime, duration, paused, readyState)
- **`get_startup_time()`** — Calculates time from page load to first frame
- **`get_results()`** — Aggregates and returns all collected data:
  - `beacons` — List of captured beacon URLs
  - `manifests` — List of manifest URLs (.m3u8, .mpd)
  - `ads` — List of ad/VAST/VMAP URLs
  - `segments` — List of video segment URLs (.ts, .m4s)
  - `errors` — List of HTTP errors and console errors
  - `startup_time` — Time to first frame in seconds
  - `player_state` — Current video player state object

### RokuPlatform
- **`start_session(app_id)`** — Launch app and begin log capture
- **`load_stream()`** — Navigate and load video stream
- **`wait_until_playing(timeout=20)`** — Wait for playback to start
- **`capture_beacons()`** — Extract ad event beacons from logs

### Validators
- **`BeaconValidator.validate(beacons, expected)`** — Verify beacon sequence matches expected events
- **`ManifestValidator.validate(manifest_url)`** — Verify ad manifest structure and ads presence

## Configuration

### environments.yaml
Define environment endpoints and settings:
```yaml
qa:
  base_url: https://qa-api.example.com
  manifest_url: https://qa-manifest.example.com
  
staging:
  base_url: https://staging-api.example.com
```

### devices.yaml
Configure device endpoints:
```yaml
roku_devices:
  - ip: 192.168.1.15
    port: 8060
  - ip: 192.168.1.16
    port: 8060
```

## Dependencies

- **pytest** — Test framework
- **pytest-xdist** — Parallel test execution
- **playwright** — Web browser automation
- **requests** — HTTP client
- **PyYAML** — YAML configuration parsing
- **appium-python-client** — Mobile device control
- **opencv-python** — Image analysis
- **ffmpeg-python** — Video processing
- **allure-pytest** — Test reporting

## Recent Enhancements

### WebPlatform Improvements
The `WebPlatform` class now provides comprehensive automated capture and analysis of SSAI workflows:

1. **Automatic Network Capture** — All HTTP requests are automatically intercepted and categorized:
   - Manifest URLs (.m3u8, .mpd files)
   - Ad configuration URLs (VAST, VMAP endpoints)
   - Beacon tracking URLs (impression, quartile, complete events)
   - Video segment URLs (.ts, .m4s files)

2. **Error Tracking** — Automatically captures:
   - HTTP errors (4xx, 5xx responses)
   - Console errors from the player or page JavaScript

3. **Performance Metrics** — Measures:
   - Time to first frame (startup time)
   - Current player state (playback position, duration, status)

4. **Test Utilities** — Includes `inject_fake_beacon()` for local testing without external beacon services

### Orchestrator Enhancements
- **Richer Results** — `execute()` now returns detailed metrics about the entire playback session
- **Manifest Detection** — Automatically detects whether ads are present in the manifest
- **Validation Integration** — Seamlessly integrates beacon and manifest validation

## Troubleshooting

- **Device connection issues:** Verify device IP and network connectivity
- **Beacon validation failures:** Check log capture settings and beacon format. Review captured beacons in results
- **Manifest errors:** Validate manifest URL and ad configuration in environments.yaml
- **Network capture not working:** Ensure Playwright page object is properly initialized and requests hook is active
- **Player state returns null:** Verify video element exists on page or manifest URL is correct

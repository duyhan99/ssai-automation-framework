import os
import pytest
from config.loader import ConfigLoader
from test_generation.scenario_builder import ScenarioBuilder
from automation_core.orchestrator import Orchestrator
from automation_core.device_manager import DeviceManager
from platforms.web.player import WebPlatform
from validation.manifest_validator import ManifestValidator
from validation.beacon_validator import BeaconValidator


# --------------------------
# Load scenarios (absolute path safe)
# --------------------------
builder = ScenarioBuilder()
scenario_path = os.path.join(os.getcwd(), "test_definitions", "happy_paths")
scenarios = builder.load_scenarios(scenario_path)

print(f"🔹 Loaded {len(scenarios)} scenario(s): {[s.get('name') for s in scenarios]}")

# --------------------------
# Parametrize only web tests
# --------------------------
web_scenarios = [s for s in scenarios if s.get("platform") == "web"]
print("Loaded scenarios:", [s.get("name") for s in web_scenarios])

@pytest.mark.parametrize("scenario", web_scenarios)
def test_ssai_web(scenario):

    # Skip if somehow non-web sneaks in
    if scenario.get("platform") != "web":
        pytest.skip("Skipping non-web test")

    config = ConfigLoader()
    manager = DeviceManager()

    # Start browser
    pw, browser, page = manager.start_web(headless=True)
    platform = WebPlatform(page)

    validators = {
        "manifest": ManifestValidator(),
        "beacon": BeaconValidator()
    }

    orchestrator = Orchestrator(platform, validators)
    results = orchestrator.execute(scenario)

    print("\n===== SSAI DEBUG =====")
    print("Beacons:", results["beacons"])
    print("Manifests:", results["manifests"])
    print("Ads:", results["ads"])
    print("Segments:", len(results["segments"]))
    print("Errors:", results["errors"])
    print("Startup Time:", results["startup_time"])
    print("Player State:", results["player_state"])

    manager.stop_web(pw, browser)
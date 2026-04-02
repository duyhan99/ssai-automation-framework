class Orchestrator:

    def __init__(self, platform, validators):
        self.platform = platform
        self.validators = validators

    def execute(self, scenario):

        url = scenario["stream"]["url"]

        self.platform.load_stream(url)
        self.platform.wait_until_playing()

        results = self.platform.get_results()

        # Manifest validation
        if scenario.get("validations", {}).get("manifest"):
            manifest_res = self.validators["manifest"].validate(url)
            # Handle both bool and dict safely
            if isinstance(manifest_res, dict):
                has_ads = manifest_res.get("has_ads", False)
            else:
                has_ads = False

            if has_ads:
                print("👉 Expecting SSAI beacons")
            else:
                print("👉 No ads expected")
            # self.validators["manifest"].validate(url)

        # Beacon validation
        if "beacons" in scenario.get("validations", {}):
            self.validators["beacon"].validate(
                results["beacons"],
                scenario["validations"]["beacons"]["expected"]
            )

        return results
    
    def _on_request(self, request):
        print("➡️ REQUEST:", request.url)

    def _on_response(self, response):
        print("⬅️ RESPONSE:", response.url, response.status)
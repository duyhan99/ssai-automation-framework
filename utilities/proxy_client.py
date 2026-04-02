import json
import time
import os

class ProxyClient:

    def __init__(self, file="proxy_output.json"):
        self.file = file

    def wait_for_output(self, timeout=20):
        start = time.time()

        while time.time() - start < timeout:
            if os.path.exists(self.file):
                return True
            time.sleep(1)

        raise Exception("Proxy output not found")

    def load(self):
        with open(self.file) as f:
            return json.load(f)

    def get_beacons(self):
        data = self.load()
        return [e["url"] for e in data["events"]]

    def get_manifests(self):
        return self.load()["manifests"]

    def get_ads(self):
        return self.load()["ads"]
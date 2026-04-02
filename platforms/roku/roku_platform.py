import time
from platforms.roku.roku_client import RokuClient
from platforms.roku.roku_logs import RokuLogCapture

class RokuPlatform:

    def __init__(self, ip):
        self.client = RokuClient(ip)
        self.logs = RokuLogCapture(ip)

    def start_session(self, app_id):
        self.logs.start()
        self.client.launch_app(app_id)
        time.sleep(5)

    def load_stream(self):
        # depends on your app navigation
        self.client.select()
        time.sleep(3)

    def wait_until_playing(self, timeout=20):
        start = time.time()

        while time.time() - start < timeout:
            logs = self.logs.get_logs()

            if any("playing" in l.lower() for l in logs):
                return True

        raise Exception("Playback did not start")

    def capture_beacons(self):
        logs = self.logs.get_logs()

        return [
            l for l in logs
            if any(k in l.lower() for k in [
                "impression", "quartile", "complete", "ad_start"
            ])
        ]

    def stop(self):
        self.logs.stop()
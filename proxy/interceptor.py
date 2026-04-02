from mitmproxy import http
import json
import time

class SSAIInterceptor:

    def __init__(self):
        self.events = []
        self.manifests = []
        self.ads = []

    def request(self, flow: http.HTTPFlow):

        url = flow.request.pretty_url

        # 🎯 Detect manifest
        if ".m3u8" in url or ".mpd" in url:
            self.manifests.append({
                "url": url,
                "time": time.time()
            })

        # 🎯 Detect ad calls (VAST / VMAP)
        if any(k in url.lower() for k in ["vast", "vmap", "ads"]):
            self.ads.append({
                "url": url,
                "time": time.time()
            })

    def response(self, flow: http.HTTPFlow):

        url = flow.request.pretty_url

        # 🎯 Detect tracking beacons
        if any(k in url.lower() for k in [
            "impression",
            "quartile",
            "midpoint",
            "complete",
            "tracking"
        ]):
            self.events.append({
                "url": url,
                "status": flow.response.status_code,
                "time": time.time()
            })

    def done(self):
        # Save results when proxy stops
        with open("proxy_output.json", "w") as f:
            json.dump({
                "events": self.events,
                "manifests": self.manifests,
                "ads": self.ads
            }, f, indent=2)

addons = [SSAIInterceptor()]
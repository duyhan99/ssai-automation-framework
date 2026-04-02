import time

class WebPlatform:

    def __init__(self, page):
        self.page = page

        # Data stores
        self.beacons = []
        self.manifests = []
        self.ads = []
        self.segments = []
        self.errors = []
        self.requests = []

        self.start_time = None
        self.first_frame_time = None

        # Hook events
        self.page.on("request", self._on_request)
        self.page.on("response", self._on_response)
        self.page.on("console", self._on_console)

    # ------------------------
    # Network capture
    # ------------------------
    def _on_request(self, request):
        url = request.url.lower()

        self.requests.append(url)

        if ".m3u8" in url or ".mpd" in url:
            self.manifests.append(url)

        if any(k in url for k in ["vast", "vmap", "ads"]):
            self.ads.append(url)

        if any(k in url for k in ["impression", "quartile", "midpoint", "complete"]):
            self.beacons.append(url)

        if any(k in url for k in [".ts", ".m4s"]):
            self.segments.append(url)

    def _on_response(self, response):
        if response.status >= 400:
            self.errors.append({
                "url": response.url,
                "status": response.status
            })

    def _on_console(self, msg):
        if msg.type == "error":
            self.errors.append({"console": msg.text})


    # ------------------------
    # Fake beacon injection (for testing)
    # ------------------------
    # def inject_fake_beacon(self):
    #     """Inject JS to simulate SSAI beacons locally"""
    #     self.page.evaluate("""
    #     () => {
    #         const video = document.querySelector('video');
    #         if (!video) return;
    #         video.addEventListener('timeupdate', () => {
    #             if(video.currentTime > 20 && video.currentTime < 30){
    #                 fetch('http://localhost:8000/fake_beacon?event=midpoint');
    #             }
    #         });
    #     }
    #     """)

    # ------------------------
    # Playback control
    # ------------------------
    def load_stream(self, url):
        self.start_time = time.time()
        self.page.goto(f"{url}")

    def wait_until_playing(self, timeout=20):
        start = time.time()

        while time.time() - start < timeout:
            is_playing = self.page.evaluate("""
                () => {
                    const v = document.querySelector('video');
                    return v && !v.paused && v.currentTime > 0;
                }
            """)

            if is_playing:
                self.first_frame_time = time.time()
                return True

        raise Exception("Playback did not start")

    # ------------------------
    # Player metrics
    # ------------------------
    def get_player_state(self):
        return self.page.evaluate("""
            () => {
                const v = document.querySelector('video');
                if (!v) return null;

                return {
                    currentTime: v.currentTime,
                    duration: v.duration,
                    paused: v.paused,
                    readyState: v.readyState
                };
            }
        """)

    def get_startup_time(self):
        if self.first_frame_time and self.start_time:
            return self.first_frame_time - self.start_time
        return None

    # ------------------------
    # Aggregated results
    # ------------------------
    def get_results(self):
        return {
            "beacons": self.beacons,
            "manifests": self.manifests,
            "ads": self.ads,
            "segments": self.segments,
            "errors": self.errors,
            "startup_time": self.get_startup_time(),
            "player_state": self.get_player_state()
        }
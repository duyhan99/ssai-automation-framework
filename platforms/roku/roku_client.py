import requests

class RokuClient:
    def __init__(self, ip):
        self.base = f"http://{ip}:8060"

    def launch_app(self, app_id):
        requests.post(f"{self.base}/launch/{app_id}")

    def keypress(self, key):
        requests.post(f"{self.base}/keypress/{key}")

    def home(self):
        self.keypress("Home")

    def select(self):
        self.keypress("Select")

    def play(self):
        self.keypress("Play")

    def pause(self):
        self.keypress("Play")  # toggle

    def back(self):
        self.keypress("Back")
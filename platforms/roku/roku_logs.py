import telnetlib
import threading
import time

class RokuLogCapture:

    def __init__(self, ip, port=8085):
        self.ip = ip
        self.port = port
        self.logs = []
        self._running = False

    def start(self):
        self._running = True
        self.tn = telnetlib.Telnet(self.ip, self.port)

        def read_logs():
            while self._running:
                try:
                    line = self.tn.read_until(b"\n", timeout=1)
                    decoded = line.decode(errors="ignore").strip()
                    if decoded:
                        self.logs.append(decoded)
                except Exception:
                    pass

        self.thread = threading.Thread(target=read_logs, daemon=True)
        self.thread.start()

    def stop(self):
        self._running = False
        try:
            self.tn.close()
        except:
            pass

    def get_logs(self):
        return self.logs

    def filter(self, keyword):
        return [l for l in self.logs if keyword in l]
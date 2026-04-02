import yaml

class ConfigLoader:
    def __init__(self, env="qa"):
        self.config = yaml.safe_load(open("config/environments.yaml"))[env]
        self.devices = yaml.safe_load(open("config/devices.yaml"))

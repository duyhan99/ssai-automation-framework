import os, glob, yaml

class ScenarioBuilder:
    def load_scenarios(self, path):
        full_path = os.path.abspath(path)
        yaml_files = glob.glob(os.path.join(full_path, "*.yaml"))
        scenarios = [yaml.safe_load(open(f, "r")) for f in yaml_files]

        print(f"Found {len(yaml_files)} YAML file(s) in {full_path}")
        return scenarios
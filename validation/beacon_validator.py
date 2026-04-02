class BeaconValidator:

    def validate(self, urls, expected_events):

        found = []

        for event in expected_events:
            if any(event in url for url in urls):
                found.append(event)

        missing = list(set(expected_events) - set(found))

        assert not missing, f"Missing beacons: {missing}"
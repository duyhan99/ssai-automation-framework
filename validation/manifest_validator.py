import requests

class ManifestValidator:
    def validate(self, url):
        text = requests.get(url).text

        assert "#EXTM3U" in text

        if "CUE" in text or "SCTE" in text:
            print("✅ SSAI markers detected")
        else:
            print("⚠️ No SSAI markers (no ads expected)")

        return True

    def has_ad_markers(self, manifest_text):
        return any(tag in manifest_text for tag in [
            "#EXT-X-CUE",
            "#EXT-X-DATERANGE",
            "SCTE35"
        ])

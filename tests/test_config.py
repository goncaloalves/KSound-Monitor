import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ksound_monitor.config import _parse_config


class ConfigParsingTests(unittest.TestCase):
    def test_uses_default_mappings_when_none_are_provided(self):
        config = _parse_config({})

        self.assertEqual("audio-headphones", config.get_icon_for_sink("USB Headphones"))
        self.assertEqual(
            "audio-volume-medium", config.get_icon_for_sink("Unknown device")
        )

    def test_invalid_regex_is_skipped_without_breaking_valid_rules(self):
        config = _parse_config(
            {
                "mappings": {
                    "(": "broken-icon",
                    ".*dock.*": "video-display",
                },
                "settings": {"default_icon": "audio-card", "poll_interval_seconds": 9},
            }
        )

        self.assertEqual("video-display", config.get_icon_for_sink("USB-C Dock"))
        self.assertEqual("audio-card", config.default_icon)
        self.assertEqual(9, config.poll_interval_seconds)


if __name__ == "__main__":
    unittest.main()

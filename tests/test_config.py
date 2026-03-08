import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ksound_monitor.config import _parse_config, _serialize_config


class ConfigParsingTests(unittest.TestCase):
    def test_uses_default_mappings_when_none_are_provided(self):
        config = _parse_config({})

        self.assertEqual(
            "audio-headphones",
            config.get_icon_for_sink("alsa_output.usb", "USB Headphones"),
        )
        self.assertEqual(
            "audio-volume-medium",
            config.get_icon_for_sink("alsa_output.unknown", "Unknown device"),
        )

    def test_invalid_regex_is_skipped_without_breaking_valid_rules(self):
        config = _parse_config(
            {
                "mappings": {
                    "(": "broken-icon",
                    ".*dock.*": "video-display",
                },
                "settings": {
                    "default_icon": "audio-card",
                    "poll_interval_seconds": 9,
                    "autostart_enabled": False,
                },
            }
        )

        self.assertEqual(
            "video-display",
            config.get_icon_for_sink("alsa_output.dock", "USB-C Dock"),
        )
        self.assertEqual("audio-card", config.default_icon)
        self.assertEqual(9, config.poll_interval_seconds)
        self.assertFalse(config.autostart_enabled)

    def test_exact_device_mapping_takes_priority_over_regex_rules(self):
        config = _parse_config(
            {
                "device_icons": {"alsa_output.usb": "audio-speakers"},
                "mappings": {".*headphone.*": "audio-headphones"},
            }
        )

        self.assertEqual(
            "audio-speakers",
            config.get_icon_for_sink("alsa_output.usb", "USB Headphones"),
        )

    def test_set_device_icon_can_add_and_remove_override(self):
        config = _parse_config({})

        config.set_device_icon("alsa_output.test", "audio-card")
        self.assertEqual("audio-card", config.device_icons["alsa_output.test"])

        config.set_device_icon("alsa_output.test", None)
        self.assertNotIn("alsa_output.test", config.device_icons)

    def test_serialize_config_preserves_exact_device_overrides(self):
        config = _parse_config({})
        config.set_device_icon("alsa_output.usb", "audio-headphones")

        serialized = _serialize_config(config)

        self.assertIn("[device_icons]", serialized)
        self.assertIn('"alsa_output.usb" = "audio-headphones"', serialized)
        self.assertIn("autostart_enabled = true", serialized)

    def test_automatic_icon_lookup_ignores_exact_device_overrides(self):
        config = _parse_config(
            {
                "device_icons": {"alsa_output.usb": "audio-card"},
                "mappings": {".*headphone.*": "audio-headphones"},
            }
        )

        self.assertEqual(
            "audio-headphones", config.get_automatic_icon_for_sink("USB Headphones")
        )

    def test_autostart_setting_defaults_to_true(self):
        config = _parse_config({})

        self.assertTrue(config.autostart_enabled)


if __name__ == "__main__":
    unittest.main()

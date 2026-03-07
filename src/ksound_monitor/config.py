"""Configuration management for KSound-Monitor."""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

# Default configuration content
DEFAULT_CONFIG = """\
# KSound-Monitor Configuration
# Device-to-icon mappings use regex patterns (case-insensitive)

[mappings]
# Pattern (regex) = "icon-name"
# Patterns are matched against the sink description

".*headphone.*" = "audio-headphones"
".*headset.*" = "audio-headset"
".*speaker.*" = "audio-speakers"
".*hdmi.*" = "video-display"
".*displayport.*" = "video-display"
".*dp.*output.*" = "video-display"
".*bluetooth.*" = "bluetooth-active"
".*usb.*" = "audio-card"

[settings]
# Default icon when no pattern matches
default_icon = "audio-volume-medium"

# Fallback polling interval in seconds (used if pactl subscribe fails)
poll_interval_seconds = 5
"""

CONFIG_DIR = Path.home() / ".config" / "ksound-monitor"
CONFIG_FILE = CONFIG_DIR / "config.toml"


@dataclass
class IconMapping:
    """A single pattern-to-icon mapping."""

    pattern: re.Pattern
    icon_name: str


@dataclass
class Config:
    """Application configuration."""

    mappings: list[IconMapping] = field(default_factory=list)
    default_icon: str = "audio-volume-medium"
    poll_interval_seconds: int = 5

    def get_icon_for_sink(self, sink_description: str) -> str:
        """Get the icon name for a sink based on its description.

        Args:
            sink_description: The sink's description string (e.g., "Built-in Audio Headphones")

        Returns:
            The icon name to use for this sink.
        """
        description_lower = sink_description.lower()
        for mapping in self.mappings:
            if mapping.pattern.search(description_lower):
                return mapping.icon_name
        return self.default_icon


def ensure_config_exists() -> Path:
    """Ensure the config directory and file exist.

    Creates the config directory and a default config file if they don't exist.

    Returns:
        Path to the config file.
    """
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(DEFAULT_CONFIG, encoding="utf-8")

    return CONFIG_FILE


def load_config() -> Config:
    """Load configuration from the config file.

    Creates a default config file if it doesn't exist.

    Returns:
        The loaded configuration.
    """
    config_path = ensure_config_exists()

    try:
        with open(config_path, "rb") as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        print(f"Warning: Failed to parse config file: {e}")
        print("Using default configuration.")
        return _parse_config({})

    return _parse_config(data)


def _parse_config(data: dict) -> Config:
    """Parse configuration data into a Config object.

    Args:
        data: Parsed TOML data.

    Returns:
        A Config object.
    """
    mappings: list[IconMapping] = []

    # Parse mappings section
    mappings_data = data.get("mappings", {})
    for pattern_str, icon_name in mappings_data.items():
        try:
            pattern = re.compile(pattern_str, re.IGNORECASE)
            mappings.append(IconMapping(pattern=pattern, icon_name=icon_name))
        except re.error as e:
            print(f"Warning: Invalid regex pattern '{pattern_str}': {e}")

    # If no mappings were loaded, use defaults
    if not mappings:
        mappings = _get_default_mappings()

    # Parse settings section
    settings = data.get("settings", {})
    default_icon = settings.get("default_icon", "audio-volume-medium")
    poll_interval = int(settings.get("poll_interval_seconds", 5))

    return Config(
        mappings=mappings,
        default_icon=default_icon,
        poll_interval_seconds=poll_interval,
    )


def _get_default_mappings() -> list[IconMapping]:
    """Get the default icon mappings.

    Returns:
        List of default IconMapping objects.
    """
    defaults = [
        (r".*headphone.*", "audio-headphones"),
        (r".*headset.*", "audio-headset"),
        (r".*speaker.*", "audio-speakers"),
        (r".*hdmi.*", "video-display"),
        (r".*displayport.*", "video-display"),
        (r".*dp.*output.*", "video-display"),
        (r".*bluetooth.*", "bluetooth-active"),
        (r".*usb.*", "audio-card"),
    ]
    return [
        IconMapping(pattern=re.compile(p, re.IGNORECASE), icon_name=icon)
        for p, icon in defaults
    ]

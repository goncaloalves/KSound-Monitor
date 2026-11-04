"""Configuration management for KSound-Monitor."""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

# Default configuration content
DEFAULT_CONFIG = """\
# KSound-Monitor Configuration
# Exact device mappings win over regex mappings.

[device_icons]
# Exact sink name = "icon-name"
# "alsa_output.usb-My_Headset-00.analog-stereo" = "audio-headphones"

[mappings]
# Pattern (regex) = "icon-name"
# Patterns are matched against the sink description

".*headphone.*" = "audio-headphones"
".*headset.*" = "audio-headset"
".*speaker.*" = "audio-speakers"
".*hdmi.*" = "video-display"
".*displayport.*" = "video-display"
".*dp.*output.*" = "video-display"
".*bluetooth.*" = "audio-headphones-bluetooth"
".*soundcore.*" = "audio-headphones-bluetooth"
".*usb.*" = "audio-card"

[settings]
# Default icon when no pattern matches
default_icon = "audio-volume-medium"

# Fallback polling interval in seconds (used if pactl subscribe fails)
poll_interval_seconds = 5

# Create an autostart entry in ~/.config/autostart
autostart_enabled = true
"""

CONFIG_DIR = Path.home() / ".config" / "ksound-monitor"
CONFIG_FILE = CONFIG_DIR / "config.toml"


@dataclass
class IconMapping:
    """A single pattern-to-icon mapping."""

    pattern_text: str
    pattern: re.Pattern
    icon_name: str


@dataclass
class Config:
    """Application configuration."""

    device_icons: dict[str, str] = field(default_factory=dict)
    mappings: list[IconMapping] = field(default_factory=list)
    default_icon: str = "audio-volume-medium"
    poll_interval_seconds: int = 5
    autostart_enabled: bool = True

    def get_icon_for_sink(self, sink_name: str, sink_description: str) -> str:
        """Get the icon name for a sink based on its description.

        Args:
            sink_name: The sink's internal name.
            sink_description: The sink's description string (e.g., "Built-in Audio Headphones")

        Returns:
            The icon name to use for this sink.
        """
        exact_icon = self.device_icons.get(sink_name)
        if exact_icon:
            return exact_icon

        return self.get_automatic_icon_for_sink(sink_description)

    def get_automatic_icon_for_sink(self, sink_description: str) -> str:
        """Get the icon from regex mappings and the default icon only."""

        description_lower = sink_description.lower()
        for mapping in self.mappings:
            if mapping.pattern.search(description_lower):
                return mapping.icon_name
        return self.default_icon

    def set_device_icon(self, sink_name: str, icon_name: str | None) -> None:
        """Set or clear an exact icon override for a sink."""
        if icon_name:
            self.device_icons[sink_name] = icon_name
        else:
            self.device_icons.pop(sink_name, None)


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


def save_config(config: Config) -> Path:
    """Save the configuration to disk."""
    config_path = ensure_config_exists()
    config_path.write_text(_serialize_config(config), encoding="utf-8")
    return config_path


def _parse_config(data: dict) -> Config:
    """Parse configuration data into a Config object.

    Args:
        data: Parsed TOML data.

    Returns:
        A Config object.
    """
    mappings: list[IconMapping] = []
    device_icons = {
        str(sink_name): str(icon_name)
        for sink_name, icon_name in data.get("device_icons", {}).items()
        if icon_name
    }

    # Parse mappings section
    mappings_data = data.get("mappings", {})
    for pattern_str, icon_name in mappings_data.items():
        try:
            pattern = re.compile(pattern_str, re.IGNORECASE)
            mappings.append(
                IconMapping(
                    pattern_text=pattern_str,
                    pattern=pattern,
                    icon_name=str(icon_name),
                )
            )
        except re.error as e:
            print(f"Warning: Invalid regex pattern '{pattern_str}': {e}")

    # If no mappings were loaded, use defaults
    if not mappings:
        mappings = _get_default_mappings()

    # Parse settings section
    settings = data.get("settings", {})
    default_icon = settings.get("default_icon", "audio-volume-medium")
    poll_interval = int(settings.get("poll_interval_seconds", 5))
    autostart_enabled = bool(settings.get("autostart_enabled", True))

    return Config(
        device_icons=device_icons,
        mappings=mappings,
        default_icon=str(default_icon),
        poll_interval_seconds=poll_interval,
        autostart_enabled=autostart_enabled,
    )


def _serialize_config(config: Config) -> str:
    """Serialize a configuration object to TOML."""
    lines = [
        "# KSound-Monitor Configuration",
        "# Exact device mappings win over regex mappings.",
        "",
        "[device_icons]",
    ]

    if config.device_icons:
        for sink_name in sorted(config.device_icons):
            lines.append(
                f"{_toml_string(sink_name)} = {_toml_string(config.device_icons[sink_name])}"
            )
    else:
        lines.append(
            '# "alsa_output.usb-My_Headset-00.analog-stereo" = "audio-headphones"'
        )

    lines.extend(["", "[mappings]"])
    for mapping in config.mappings:
        lines.append(
            f"{_toml_string(mapping.pattern_text)} = {_toml_string(mapping.icon_name)}"
        )

    lines.extend(
        [
            "",
            "[settings]",
            f"default_icon = {_toml_string(config.default_icon)}",
            f"poll_interval_seconds = {config.poll_interval_seconds}",
            f"autostart_enabled = {_toml_bool(config.autostart_enabled)}",
            "",
        ]
    )
    return "\n".join(lines)


def _toml_string(value: str) -> str:
    """Render a TOML string literal."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _toml_bool(value: bool) -> str:
    """Render a TOML boolean literal."""
    return "true" if value else "false"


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
        (r".*bluetooth.*", "audio-headphones-bluetooth"),
        (r".*soundcore.*", "audio-headphones-bluetooth"),
        (r".*usb.*", "audio-card"),
    ]
    return [
        IconMapping(
            pattern_text=p, pattern=re.compile(p, re.IGNORECASE), icon_name=icon
        )
        for p, icon in defaults
    ]

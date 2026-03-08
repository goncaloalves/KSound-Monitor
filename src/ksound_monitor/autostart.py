"""KDE/desktop autostart integration."""

from pathlib import Path

from .config import Config

AUTOSTART_DIR = Path.home() / ".config" / "autostart"
AUTOSTART_FILE = AUTOSTART_DIR / "ksound-monitor.desktop"

DESKTOP_ENTRY = """[Desktop Entry]
Type=Application
Name=KSound Monitor
GenericName=Audio Output Monitor
Comment=System tray agent for monitoring and switching audio output devices
Exec=ksound-monitor
Icon=audio-card
Terminal=false
Categories=AudioVideo;Audio;Mixer;Qt;KDE;
Keywords=audio;sound;speakers;headphones;output;pulseaudio;pipewire;
StartupNotify=false
X-KDE-autostart-condition=true
"""


def sync_autostart(config: Config) -> None:
    """Ensure the user's KDE autostart entry matches the config."""
    if config.autostart_enabled:
        AUTOSTART_DIR.mkdir(parents=True, exist_ok=True)
        AUTOSTART_FILE.write_text(DESKTOP_ENTRY, encoding="utf-8")
    elif AUTOSTART_FILE.exists():
        AUTOSTART_FILE.unlink()

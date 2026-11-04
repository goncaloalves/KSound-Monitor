"""KDE/desktop autostart integration."""

import sys

from pathlib import Path

from .config import Config

AUTOSTART_DIR = Path.home() / ".config" / "autostart"
AUTOSTART_FILE = AUTOSTART_DIR / "ksound-monitor.desktop"


def _executable_path() -> str:
    """Return the path to use in the autostart desktop entry.

    When running from a PyInstaller bundle, uses the actual binary path
    unless installed system-wide under /usr/lib/ksound-monitor, where
    the /usr/bin/ksound-monitor wrapper should be used.
    """
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable).resolve()
        if str(exe) == "/usr/lib/ksound-monitor/ksound-monitor" and Path("/usr/bin/ksound-monitor").exists():
            return "ksound-monitor"
        return str(exe)
    return "ksound-monitor"


def _desktop_entry(exec_path: str) -> str:
    desktop_entry = """[Desktop Entry]
Type=Application
Name=KSound Monitor
GenericName=Audio Output Monitor
Comment=System tray agent for monitoring and switching audio output devices
Exec=%s
Icon=audio-card
Terminal=false
Categories=AudioVideo;Audio;Mixer;Qt;KDE;
Keywords=audio;sound;speakers;headphones;output;pulseaudio;pipewire;
StartupNotify=false
X-KDE-autostart-condition=true
"""
    return desktop_entry % exec_path


def sync_autostart(config: Config) -> None:
    """Ensure the user's KDE autostart entry matches the config."""
    if config.autostart_enabled:
        AUTOSTART_DIR.mkdir(parents=True, exist_ok=True)
        AUTOSTART_FILE.write_text(
            _desktop_entry(_executable_path()), encoding="utf-8"
        )
    elif AUTOSTART_FILE.exists():
        AUTOSTART_FILE.unlink()

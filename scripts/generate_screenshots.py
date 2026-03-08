"""Generate README screenshots for KSound-Monitor."""

from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication, QMenu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ksound_monitor.config import Config, _get_default_mappings  # noqa: E402
from ksound_monitor.dialogs import ConfigureDialog, IconPickerDialog  # noqa: E402
from ksound_monitor.switcher import Sink  # noqa: E402


def save_widget(widget, path: Path) -> None:
    widget.show()
    QApplication.processEvents()
    pixmap = widget.grab()
    path.parent.mkdir(parents=True, exist_ok=True)
    pixmap.save(str(path))
    widget.close()


def build_menu() -> QMenu:
    menu = QMenu()
    menu.setTitle("KSound Monitor")
    for title, checked in [
        ("Built-in Audio Analog Stereo", False),
        ("USB Headset", True),
        ("LG HDR 4K (HDMI)", False),
    ]:
        action = menu.addAction(title)
        action.setCheckable(True)
        action.setChecked(checked)

    menu.addSeparator()
    menu.addAction("Configure...")
    menu.addSeparator()
    menu.addAction("Quit")
    return menu


def main() -> int:
    app = QApplication(sys.argv)

    config = Config(
        device_icons={
            "alsa_output.usb-headset": "audio-headphones",
            "alsa_output.hdmi": "video-display",
        },
        mappings=_get_default_mappings(),
        default_icon="audio-volume-medium",
        poll_interval_seconds=5,
        autostart_enabled=True,
    )

    sinks = [
        Sink(1, "alsa_output.pci-analog", "Built-in Audio Analog Stereo", "RUNNING"),
        Sink(2, "alsa_output.usb-headset", "USB Headset", "IDLE"),
        Sink(3, "alsa_output.hdmi", "LG HDR 4K", "SUSPENDED"),
    ]

    screenshots_dir = ROOT / "docs" / "screenshots"

    configure_dialog = ConfigureDialog(config, sinks)
    save_widget(configure_dialog, screenshots_dir / "configure-dialog.png")

    icon_picker = IconPickerDialog("audio-headphones")
    save_widget(icon_picker, screenshots_dir / "icon-picker.png")

    menu = build_menu()
    menu.ensurePolished()
    menu.adjustSize()
    save_widget(menu, screenshots_dir / "tray-menu.png")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

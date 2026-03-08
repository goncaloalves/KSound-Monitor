"""System tray icon and menu implementation."""

from typing import TYPE_CHECKING

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from .dialogs import ConfigureDialog

if TYPE_CHECKING:
    from PySide6.QtWidgets import QApplication

    from .config import Config


class TrayIcon:
    """System tray icon with context menu for audio device switching."""

    def __init__(self, app: "QApplication", config: "Config"):
        """Initialize the tray icon.

        Args:
            app: The Qt application instance.
            config: The application configuration.
        """
        self._app = app
        self._config = config
        self._current_sink_name: str | None = None
        self._current_sink_description: str | None = None

        # Create the system tray icon
        self._tray = QSystemTrayIcon()
        self._tray.setToolTip("KSound Monitor")

        # Set initial icon
        self._set_icon(self._config.default_icon)

        # Create context menu
        self._menu = QMenu()
        self._tray.setContextMenu(self._menu)

        # Show the tray icon
        self._tray.show()

    def update_icon(self, sink_name: str, sink_description: str) -> None:
        """Update the tray icon based on the current sink.

        Args:
            sink_name: The name of the current default sink.
            sink_description: The description of the current default sink.
        """
        self._current_sink_name = sink_name
        self._current_sink_description = sink_description
        icon_name = self._config.get_icon_for_sink(sink_name, sink_description)
        self._set_icon(icon_name)
        self._tray.setToolTip(f"Audio: {sink_description}")

    def _set_icon(self, icon_name: str) -> None:
        """Set the tray icon.

        Args:
            icon_name: The name of the icon (from the system theme).
        """
        icon = QIcon.fromTheme(icon_name)
        if icon.isNull():
            # Fallback to default icon if the requested one isn't found
            icon = QIcon.fromTheme(self._config.default_icon)
        if icon.isNull():
            # Last resort fallback
            icon = QIcon.fromTheme("audio-volume-medium")
        self._tray.setIcon(icon)

    def rebuild_menu(self) -> None:
        """Rebuild the context menu with current sinks."""
        # Import here to avoid circular imports
        from .switcher import AudioSwitcher

        self._menu.clear()

        # Get available sinks
        sinks = AudioSwitcher.get_sinks()
        default_sink_name = AudioSwitcher.get_default_sink_name()

        # Add sink entries
        for sink in sinks:
            action = QAction(sink.display_name, self._menu)
            action.setCheckable(True)
            action.setChecked(sink.name == default_sink_name)

            # Use a closure to capture the sink name
            sink_name = sink.name
            action.triggered.connect(
                lambda checked, name=sink_name: self._on_sink_selected(name)
            )

            self._menu.addAction(action)

        # Add separator and quit
        if sinks:
            self._menu.addSeparator()

        configure_action = QAction("Configure...", self._menu)
        configure_action.triggered.connect(self._open_configure_dialog)
        self._menu.addAction(configure_action)

        self._menu.addSeparator()

        quit_action = QAction("Quit", self._menu)
        quit_action.triggered.connect(self._app.quit)
        self._menu.addAction(quit_action)

    def _on_sink_selected(self, sink_name: str) -> None:
        """Handle sink selection from the menu.

        Args:
            sink_name: The name of the selected sink.
        """
        from .switcher import AudioSwitcher

        if AudioSwitcher.set_default_sink(sink_name):
            if not AudioSwitcher.move_sink_inputs_to_sink(sink_name):
                print(
                    f"Warning: switched default sink but failed to move active streams: {sink_name}"
                )
        else:
            print(f"Failed to switch to sink: {sink_name}")

    def _open_configure_dialog(self) -> None:
        """Open the per-device icon configuration dialog."""
        from .switcher import AudioSwitcher

        sinks = AudioSwitcher.get_sinks()
        dialog = ConfigureDialog(self._config, sinks)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        if self._current_sink_name and self._current_sink_description:
            self.update_icon(self._current_sink_name, self._current_sink_description)
        self.rebuild_menu()

    def show(self) -> None:
        """Show the tray icon."""
        self._tray.show()

    def hide(self) -> None:
        """Hide the tray icon."""
        self._tray.hide()

    @property
    def is_available(self) -> bool:
        """Check if the system tray is available."""
        return QSystemTrayIcon.isSystemTrayAvailable()

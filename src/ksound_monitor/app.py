"""Main application wiring for KSound-Monitor."""

import signal
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QSystemTrayIcon

from .autostart import sync_autostart
from .config import Config, load_config
from .monitor import AudioMonitor
from .tray import TrayIcon


class KSoundMonitorApp:
    """Main application class that wires all components together."""

    def __init__(self):
        """Initialize the application."""
        # Load configuration
        self._config: Config = load_config()
        sync_autostart(self._config)

        # Create Qt application
        self._app = QApplication(sys.argv)
        self._app.setApplicationName("KSound Monitor")
        self._app.setQuitOnLastWindowClosed(False)  # Keep running when no windows

        # Check if system tray is available
        if not QSystemTrayIcon.isSystemTrayAvailable():
            print("Error: System tray is not available on this system.")
            sys.exit(1)

        # Create components
        self._tray = TrayIcon(self._app, self._config)
        self._monitor = AudioMonitor(self._config)

        # Connect signals
        self._monitor.default_sink_changed.connect(self._on_sink_changed)

        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()

    def _setup_signal_handlers(self) -> None:
        """Setup Unix signal handlers for graceful shutdown."""
        # Handle SIGINT (Ctrl+C) and SIGTERM
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        # We need a timer to allow Python to process signals
        # Qt blocks Python signal handling, so we use a timer to periodically
        # give Python a chance to handle signals
        self._signal_timer = QTimer()
        self._signal_timer.timeout.connect(lambda: None)
        self._signal_timer.start(500)

    def _signal_handler(self, signum: int, frame) -> None:
        """Handle Unix signals.

        Args:
            signum: The signal number.
            frame: The current stack frame.
        """
        print(f"\nReceived signal {signum}, shutting down...")
        self.quit()

    def _on_sink_changed(self, sink_name: str, sink_description: str) -> None:
        """Handle default sink change events.

        Args:
            sink_name: The name of the new default sink.
            sink_description: The description of the new default sink.
        """
        self._tray.update_icon(sink_name, sink_description)
        self._tray.rebuild_menu()

    def run(self) -> int:
        """Run the application.

        Returns:
            The application exit code.
        """
        # Build initial menu
        self._tray.rebuild_menu()

        # Start monitoring
        self._monitor.start()

        # Run the Qt event loop
        return self._app.exec()

    def quit(self) -> None:
        """Quit the application gracefully."""
        self._monitor.stop()
        self._tray.hide()
        self._app.quit()

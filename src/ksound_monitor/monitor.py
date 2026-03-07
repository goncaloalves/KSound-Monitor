"""Audio event monitoring via pactl subscribe."""

import re
import subprocess
from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QProcess, QTimer, Signal

if TYPE_CHECKING:
    from .config import Config

# Pattern: Event 'change' on sink #0
EVENT_PATTERN = re.compile(r"Event '(\w+)' on ([\w-]+)(?: #(\d+))?")


class AudioMonitor(QObject):
    """Monitors audio sink changes using pactl subscribe.

    Emits signals when the default sink changes, allowing the UI to update.
    Falls back to polling if pactl subscribe fails.
    """

    # Emitted when the default sink may have changed
    # The string is the sink description (for icon mapping)
    default_sink_changed = Signal(str, str)  # sink_name, sink_description

    def __init__(self, config: "Config", parent: QObject | None = None):
        super().__init__(parent)
        self._config = config
        self._process: QProcess | None = None
        self._poll_timer: QTimer | None = None
        self._last_sink_name: str | None = None
        self._restart_attempts = 0
        self._max_restart_attempts = 3

    def start(self) -> None:
        """Start monitoring for audio sink changes."""
        self._start_subscribe()

    def stop(self) -> None:
        """Stop monitoring."""
        if self._process:
            self._process.terminate()
            self._process.waitForFinished(1000)
            self._process = None

        if self._poll_timer:
            self._poll_timer.stop()
            self._poll_timer = None

    def _start_subscribe(self) -> None:
        """Start the pactl subscribe process."""
        if self._process:
            self._process.terminate()
            self._process.waitForFinished(1000)

        self._process = QProcess(self)
        self._process.setProgram("pactl")
        self._process.setArguments(["subscribe"])
        self._process.readyReadStandardOutput.connect(self._on_stdout)
        self._process.finished.connect(self._on_process_finished)
        self._process.errorOccurred.connect(self._on_process_error)
        self._process.start()

        # Check initial state
        self._check_default_sink()

    def _on_stdout(self) -> None:
        """Handle stdout from pactl subscribe."""
        if not self._process:
            return

        while self._process.canReadLine():
            line = self._process.readLine().data().decode("utf-8").strip()
            self._parse_event(line)

    def _parse_event(self, line: str) -> None:
        """Parse a pactl subscribe event line.

        Args:
            line: The event line from pactl subscribe.
        """
        match = EVENT_PATTERN.match(line)
        if not match:
            return

        event_type = match.group(1)  # 'new', 'change', 'remove'
        object_type = match.group(2)  # 'sink', 'sink-input', 'source', 'server'

        # We care about sink changes and server changes (which include default sink changes)
        if object_type in ("sink", "server") and event_type in (
            "change",
            "new",
            "remove",
        ):
            self._check_default_sink()

    def _check_default_sink(self) -> None:
        """Check the current default sink and emit signal if it changed."""
        # Import here to avoid circular imports
        from .switcher import AudioSwitcher

        sink = AudioSwitcher.get_default_sink()
        if sink and sink.name != self._last_sink_name:
            self._last_sink_name = sink.name
            self.default_sink_changed.emit(sink.name, sink.description)

    def _on_process_finished(
        self, exit_code: int, exit_status: QProcess.ExitStatus
    ) -> None:
        """Handle pactl subscribe process termination."""
        # If the process was terminated normally (by us), don't restart
        if exit_status == QProcess.ExitStatus.NormalExit and exit_code == 0:
            return

        self._restart_attempts += 1

        if self._restart_attempts <= self._max_restart_attempts:
            # Try to restart after a short delay
            QTimer.singleShot(2000, self._start_subscribe)
        else:
            # Fall back to polling
            print("pactl subscribe failed repeatedly, falling back to polling")
            self._start_polling()

    def _on_process_error(self, error: QProcess.ProcessError) -> None:
        """Handle pactl subscribe process errors."""
        if error == QProcess.ProcessError.FailedToStart:
            print("Failed to start pactl. Is pulseaudio-utils installed?")
            self._start_polling()

    def _start_polling(self) -> None:
        """Start polling for sink changes as a fallback."""
        if self._poll_timer:
            return

        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._check_default_sink)
        self._poll_timer.start(self._config.poll_interval_seconds * 1000)

        # Check immediately
        self._check_default_sink()

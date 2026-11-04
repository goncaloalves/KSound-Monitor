"""Entry point for KSound-Monitor."""

import sys


def main() -> int:
    """Main entry point for the application.

    Returns:
        The exit code.
    """
    from ksound_monitor.app import KSoundMonitorApp

    app = KSoundMonitorApp()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())

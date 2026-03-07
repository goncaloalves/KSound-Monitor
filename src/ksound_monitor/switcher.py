"""Audio sink listing and switching via pactl."""

import json
import subprocess
from dataclasses import dataclass


@dataclass
class Sink:
    """Represents an audio sink (output device)."""

    index: int
    name: str
    description: str
    state: str  # "RUNNING", "IDLE", "SUSPENDED"

    @property
    def display_name(self) -> str:
        """Get a user-friendly display name for this sink."""
        return self.description or self.name


class AudioSwitcher:
    """Handles listing and switching audio sinks via pactl."""

    @staticmethod
    def get_sinks() -> list[Sink]:
        """Get a list of all available audio sinks.

        Returns:
            List of Sink objects.
        """
        try:
            result = subprocess.run(
                ["pactl", "-f", "json", "list", "sinks"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                print(f"pactl error: {result.stderr}")
                return []

            data = json.loads(result.stdout)
            sinks = []
            for item in data:
                sink = Sink(
                    index=item.get("index", 0),
                    name=item.get("name", ""),
                    description=item.get("description", ""),
                    state=item.get("state", "UNKNOWN"),
                )
                sinks.append(sink)
            return sinks

        except subprocess.TimeoutExpired:
            print("pactl timed out")
            return []
        except json.JSONDecodeError as e:
            print(f"Failed to parse pactl output: {e}")
            return []
        except FileNotFoundError:
            print("pactl not found. Is pulseaudio-utils installed?")
            return []

    @staticmethod
    def get_default_sink_name() -> str | None:
        """Get the name of the default audio sink.

        Returns:
            The sink name, or None if it couldn't be determined.
        """
        try:
            result = subprocess.run(
                ["pactl", "get-default-sink"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                return None
            return result.stdout.strip()

        except (subprocess.TimeoutExpired, FileNotFoundError):
            return None

    @staticmethod
    def set_default_sink(sink_name: str) -> bool:
        """Set the default audio sink.

        Args:
            sink_name: The name of the sink to set as default.

        Returns:
            True if successful, False otherwise.
        """
        try:
            result = subprocess.run(
                ["pactl", "set-default-sink", sink_name],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return result.returncode == 0

        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    @staticmethod
    def move_sink_inputs_to_sink(sink_name: str) -> bool:
        """Move active playback streams to the selected sink.

        Args:
            sink_name: The target sink name.

        Returns:
            True if the operation completed without command failures, False otherwise.
        """
        try:
            result = subprocess.run(
                ["pactl", "-f", "json", "list", "sink-inputs"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                return False

            sink_inputs = json.loads(result.stdout)
            for item in sink_inputs:
                input_index = item.get("index")
                if input_index is None:
                    continue

                move_result = subprocess.run(
                    ["pactl", "move-sink-input", str(input_index), sink_name],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if move_result.returncode != 0:
                    return False

            return True

        except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
            return False

    @staticmethod
    def get_default_sink() -> Sink | None:
        """Get the default sink as a Sink object.

        Returns:
            The default Sink, or None if it couldn't be determined.
        """
        default_name = AudioSwitcher.get_default_sink_name()
        if not default_name:
            return None

        sinks = AudioSwitcher.get_sinks()
        for sink in sinks:
            if sink.name == default_name:
                return sink

        return None

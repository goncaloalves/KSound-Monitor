import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ksound_monitor.switcher import AudioSwitcher, Sink


class CompletedProcess:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class AudioSwitcherTests(unittest.TestCase):
    @patch("ksound_monitor.switcher.subprocess.run")
    def test_get_sinks_parses_json_output(self, run_mock):
        run_mock.return_value = CompletedProcess(
            stdout=json.dumps(
                [
                    {
                        "index": 1,
                        "name": "alsa_output.usb",
                        "description": "USB Speakers",
                        "state": "RUNNING",
                    }
                ]
            )
        )

        sinks = AudioSwitcher.get_sinks()

        self.assertEqual([Sink(1, "alsa_output.usb", "USB Speakers", "RUNNING")], sinks)

    @patch("ksound_monitor.switcher.subprocess.run")
    def test_move_sink_inputs_to_sink_moves_each_input(self, run_mock):
        run_mock.side_effect = [
            CompletedProcess(
                stdout=json.dumps(
                    [
                        {"index": 7},
                        {"index": 9},
                    ]
                )
            ),
            CompletedProcess(),
            CompletedProcess(),
        ]

        result = AudioSwitcher.move_sink_inputs_to_sink("alsa_output.hdmi")

        self.assertTrue(result)
        self.assertEqual(
            [
                ["pactl", "-f", "json", "list", "sink-inputs"],
                ["pactl", "move-sink-input", "7", "alsa_output.hdmi"],
                ["pactl", "move-sink-input", "9", "alsa_output.hdmi"],
            ],
            [call.args[0] for call in run_mock.call_args_list],
        )


if __name__ == "__main__":
    unittest.main()

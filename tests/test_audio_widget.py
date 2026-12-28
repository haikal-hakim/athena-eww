import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / ".config/eww/bar/scripts/audio_mic.sh"


class AudioWidgetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        commands = Path(temp.name)
        self.env = dict(os.environ, PATH=f"{commands}:{os.environ['PATH']}")
        pactl = commands / "pactl"
        pactl.write_text('#!/bin/bash\n[[ "$1" == subscribe ]] || exit 1\nexec cat\n')
        pactl.chmod(0o755)
        wpctl = commands / "wpctl"
        wpctl.write_text('''#!/bin/bash
[[ "$1" == get-volume ]] || exit 1
case "$2" in
  @DEFAULT_AUDIO_SINK@) echo 'Volume: 0.75 [MUTED]' ;;
  @DEFAULT_AUDIO_SOURCE@) echo 'Volume: 0.27' ;;
  *) exit 1 ;;
esac
''')
        wpctl.chmod(0o755)

    def updates(self, *events):
        result = subprocess.run([str(SCRIPT)], input="\n".join((*events, "")),
                                env=self.env, capture_output=True, text=True,
                                check=True, timeout=5)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_publishes_initial_speaker_and_microphone_mute_indicators(self):
        self.assertEqual(self.updates(), [{"audio": "muted", "mic": "unmuted"}])

    def test_refreshes_indicators_for_device_and_default_changes(self):
        for event in ("change' on sink", "change' on source", "change' on server",
                      "new' on sink", "new' on source", "remove' on sink", "remove' on source"):
            with self.subTest(event=event):
                self.assertEqual(self.updates(f"Event '{event} #42"),
                                 [{"audio": "muted", "mic": "unmuted"}] * 2)

    def test_client_queries_and_unrelated_events_do_not_refresh_indicators(self):
        self.assertEqual(self.updates("Event 'new' on client #1",
                                      "Event 'change' on client #1",
                                      "Event 'remove' on client #1",
                                      "Event 'change' on sink-input #2",
                                      "Event 'change' on source-output #3",
                                      "Event 'change' on sink #invalid"),
                         [{"audio": "muted", "mic": "unmuted"}])

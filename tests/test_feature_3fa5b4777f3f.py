"""A failed LeRobot export leaves the output path ready for the same command.

The source reader and encoder are substituted, so this runs without pyarrow or ffmpeg.
"""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from robot_reel import lerobot

TRACE = json.loads((Path(__file__).resolve().parents[1]/"docs/lerobot/episode.json").read_text())


def encode(*args):
    args[4].write_bytes(b"clip")


def failing_encode(error, during=lambda target: None):
    """Encode the first camera, then fail partway through the second."""
    calls = []

    def fake(*args):
        target = args[4]
        target.write_bytes(b"partial")
        calls.append(target)
        if len(calls) == 2:
            during(target)
            raise error

    return fake


class FailedExportTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.output = Path(temporary.name)/"replay"

    def export(self, encoder=encode, check=lerobot.verify):
        with mock.patch.object(lerobot, "Source", lambda *args: None), \
                mock.patch.object(lerobot, "read_episode", lambda *args: copy.deepcopy(TRACE)), \
                mock.patch.object(lerobot, "encode_video", encoder), \
                mock.patch.object(lerobot, "encode_images", encoder), \
                mock.patch.object(lerobot, "check_media", check):
            return lerobot.export("dataset", 0, self.output)

    def test_encoding_failure_reraises_and_the_same_call_then_succeeds(self):
        error = ValueError("cannot read camera video")
        with self.assertRaises(ValueError) as caught:
            self.export(failing_encode(error))
        self.assertIs(caught.exception, error)
        self.assertFalse(self.output.exists())
        self.export()
        lerobot.verify(self.output)

    def test_rejected_replay_is_removed_after_the_final_media_check(self):
        written = []

        def reject(directory):
            written.extend(p.name for p in Path(directory).rglob("*") if p.is_file())
            raise ValueError("wrong frame count")

        with self.assertRaisesRegex(ValueError, "wrong frame count"):
            self.export(check=reject)
        self.assertTrue({"episode.json", "index.html", "manifest.json"} <= set(written))
        self.assertEqual(len(written), 3+len(TRACE["cameras"]))
        self.assertFalse(self.output.exists())

    def test_interrupt_keeps_an_existing_empty_output_directory_empty(self):
        self.output.mkdir()
        with self.assertRaises(KeyboardInterrupt):
            self.export(failing_encode(KeyboardInterrupt()))
        self.assertTrue(self.output.is_dir())
        self.assertEqual(list(self.output.iterdir()), [])

    def test_non_empty_output_is_refused_and_untouched(self):
        self.output.mkdir()
        (self.output/"index.html").write_text("mine")
        with self.assertRaisesRegex(ValueError, "is not empty"):
            self.export()
        self.assertEqual([p.name for p in self.output.iterdir()], ["index.html"])
        self.assertEqual((self.output/"index.html").read_text(), "mine")

    def test_files_added_by_someone_else_survive(self):
        def add(target):
            (self.output/"notes.txt").write_text("keep")
            (target.parent/"other.mp4").write_bytes(b"keep")

        with self.assertRaisesRegex(ValueError, "boom"):
            self.export(failing_encode(ValueError("boom"), add))
        left = sorted(p.relative_to(self.output).as_posix() for p in self.output.rglob("*"))
        self.assertEqual(left, ["cameras", "cameras/other.mp4", "notes.txt"])

    def test_cleanup_error_does_not_hide_the_export_error_or_stop_cleanup(self):
        unlink = Path.unlink

        def locked(path, *args, **kwargs):
            if path.name == "episode.json":
                raise PermissionError("locked")
            return unlink(path, *args, **kwargs)

        def reject(directory):
            raise ValueError("wrong frame count")

        with mock.patch.object(Path, "unlink", locked), self.assertRaisesRegex(ValueError, "wrong frame count"):
            self.export(check=reject)
        self.assertEqual([p.name for p in self.output.iterdir()], ["episode.json"])


if __name__ == "__main__":
    unittest.main()

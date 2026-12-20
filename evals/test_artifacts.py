import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from artifacts import read_artifact, write_report
from grade import grade


class CompletedRunTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.run = self.root / "run"
        self.run.mkdir()

    def make_link(self, path, target):
        try:
            path.symlink_to(target, target_is_directory=target.is_dir())
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Windows requires permission to create symbolic links")
            raise

    def test_parent_path_is_rejected(self):
        with self.assertRaises(ValueError):
            read_artifact(self.run, self.run / ".." / "outside.md")

    def test_directory_is_rejected(self):
        with self.assertRaises(ValueError):
            read_artifact(self.run, self.run)

    def test_report_replaces_previous_content(self):
        report = self.run / "grading.json"
        write_report(report, "previous")
        write_report(report, "mis à jour")
        self.assertEqual(read_artifact(self.run, report), "mis à jour")
        self.assertEqual(list(self.run.iterdir()), [report])

    def test_project_directory_must_stay_inside_run(self):
        outside = self.root / "other-project"
        outside.mkdir()
        self.make_link(self.run / "project", outside)
        for eval_id in range(1, 5):
            with self.subTest(eval_id=eval_id), self.assertRaises(ValueError):
                grade(self.run, eval_id)

    def test_report_input_must_stay_inside_run(self):
        source = self.root / "other.md"
        source.write_text("separate result")
        self.make_link(self.run / "agent-summary.md", source)
        with self.assertRaises(ValueError):
            grade(self.run, 3)

    def test_report_replaces_existing_link(self):
        original = self.root / "original.json"
        original.write_text("original")
        report = self.run / "grading.json"
        self.make_link(report, original)
        write_report(report, "updated")
        self.assertEqual(original.read_text(), "original")
        self.assertFalse(report.is_symlink())
        self.assertEqual(report.read_text(), "updated")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires FIFO support")
    def test_special_file_is_rejected(self):
        path = self.run / "timing.json"
        os.mkfifo(path)
        with self.assertRaises(ValueError):
            read_artifact(self.run, path)

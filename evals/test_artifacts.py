import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from artifacts import read_artifact, write_report
from grade import FIXTURE, grade


class CompletedRunTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.run = self.root / "run"
        self.run.mkdir()

    def test_project_directory_must_stay_inside_run(self):
        outside = self.root / "other-project"
        outside.mkdir()
        (self.run / "project").symlink_to(outside, target_is_directory=True)
        for eval_id in range(1, 5):
            with self.subTest(eval_id=eval_id), self.assertRaises(ValueError):
                grade(self.run, eval_id)

    def test_report_input_must_stay_inside_run(self):
        source = self.root / "other.md"
        source.write_text("separate result")
        (self.run / "agent-summary.md").symlink_to(source)
        with self.assertRaises(ValueError):
            grade(self.run, 3)

    def test_report_replaces_existing_link(self):
        original = self.root / "original.json"
        original.write_text("original")
        report = self.run / "grading.json"
        report.symlink_to(original)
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

    def test_missing_rewrites_cannot_earn_full_marks(self):
        outputs = self.run / "outputs"
        outputs.mkdir()
        (outputs / "report.md").write_text("findings")
        for eval_id in (1, 2):
            with self.subTest(eval_id=eval_id):
                result = grade(self.run, eval_id)
                self.assertGreater(result["summary"]["failed"], 0)

    def test_check_only_evaluation_inspects_the_working_copy(self):
        project = self.run / "project"
        project.mkdir()
        (project / "README.md").write_text("rewritten")
        (project / "CLAUDE.md").write_bytes((FIXTURE / "CLAUDE.md").read_bytes())
        result = grade(self.run, 3)
        protected = {e["text"].split()[0]: e["passed"] for e in result["expectations"]
                     if "was left unmodified" in e["text"]}
        self.assertEqual(protected, {"CLAUDE.md": True, "README.md": False})

    def test_empty_reports_are_not_deliverables(self):
        outputs = self.run / "outputs"
        outputs.mkdir()
        (outputs / "report.md").write_text("   \n")
        for eval_id in range(1, 5):
            with self.subTest(eval_id=eval_id):
                result = grade(self.run, eval_id)
                self.assertFalse(result["expectations"][0]["passed"])

    def test_missing_working_copy_has_no_preservation_evidence(self):
        for label in ("missing", "regular file"):
            if label == "regular file":
                (self.run / "project").touch()
            with self.subTest(label=label):
                checks = grade(self.run, 3)["expectations"]
                self.assertFalse(any(c["passed"] for c in checks if "was left unmodified" in c["text"]))

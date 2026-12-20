"""Filesystem boundaries for completed evaluation runs."""

import os
import tempfile
from pathlib import Path


def within(root, path):
    root = root.resolve()
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"artifact outside {root}: {path}")
    return resolved


def read_artifact(root, path):
    path = within(root, path)
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f"expected a regular artifact: {path}")
    return path.read_text(encoding="utf-8")


def write_report(destination, text):
    # A previous run may have left a link at the destination.
    report = tempfile.NamedTemporaryFile(dir=destination.parent, delete=False)
    temporary = Path(report.name)
    try:
        with report:
            report.write(text.encode("utf-8"))
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)

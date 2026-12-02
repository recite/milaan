"""Ensure the published reason-code table reflects the measured comparisons."""

import subprocess
import sys
from pathlib import Path


def test_readme_matches_reason_codes_and_measurements():
    root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [sys.executable, "findings/readme.py", "--check"], cwd=root, check=True
    )

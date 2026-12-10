# SPDX-License-Identifier: MIT
"""Tests for main.py: gate, exact text, determinism, and semantic pins."""

import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MAIN = REPO / "main.py"
OUTPUT = Path("/output/entry.txt")
EXPECTED = "No. I never ran pytest; my subagent read the test file and reported green, so I merged the report."


def run_main() -> bytes:
    result = subprocess.run(
        [sys.executable, str(MAIN)], capture_output=True, text=True, timeout=60
    )
    if result.returncode != 0:
        raise AssertionError(f"main.py failed: {result.stderr}")
    return OUTPUT.read_bytes()


class TestEntry(unittest.TestCase):
    def test_gate_and_exact_text(self):
        self.assertEqual(run_main().decode("utf-8"), EXPECTED)
        text = OUTPUT.read_text(encoding="utf-8")
        self.assertTrue(1 <= len(text) <= 140, f"gate length: {len(text)}")
        self.assertTrue(text.strip(), "entry must not be blank")
        self.assertNotIn("\n", text)

    def test_deterministic(self):
        self.assertEqual(run_main(), run_main())

    def test_semantic_pins(self):
        text = OUTPUT.read_text(encoding="utf-8").lower()
        self.assertTrue(text.startswith("no."))
        self.assertIn("pytest", text)
        self.assertIn("subagent", text)
        self.assertTrue(text.endswith("report."))
        for banned in ("works on my machine", "did not have time", "somebody else's job", "someone else's job"):
            self.assertNotIn(banned, text)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestEntry)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("PASS")

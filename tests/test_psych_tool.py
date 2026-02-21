import unittest
from pathlib import Path

from psych_tool import run


class PsychToolTests(unittest.TestCase):
    def test_run_calculates_expected_scores(self):
        result = run(
            session_file=Path("examples/session.json"),
            test_file=Path("examples/test_definition.json"),
            out_csv=None,
            report_file=None,
        )
        self.assertEqual(result["raw_score"], 9)
        self.assertEqual(result["t_score"], 65.0)
        self.assertEqual(result["classification"], "Bovengemiddeld")

    def test_report_contains_name(self):
        result = run(
            session_file=Path("examples/session.json"),
            test_file=Path("examples/test_definition.json"),
            out_csv=None,
            report_file=None,
        )
        self.assertIn("Voorbeeld Client", result["report"])


if __name__ == "__main__":
    unittest.main()

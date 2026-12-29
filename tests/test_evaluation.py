import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import evaluate


class CloudEvidence(unittest.TestCase):
    def test_snapshot_decisions(self):
        result = evaluate.evaluate(Path(__file__).resolve().with_name("cloud.json"))
        self.assertEqual(result["matrix"],{"PASS -> PASS":4, "FAIL -> FAIL":4,
                         "NOT_VERIFIED -> NOT_VERIFIED":3,"REVIEW_REQUIRED -> REVIEW_REQUIRED":1})

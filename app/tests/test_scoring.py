import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from scoring import score_subnet, rank_subnets, template_brief
from server import FIXTURES

class TestScoring(unittest.TestCase):
    def test_fragile_flagged(self):
        r = score_subnet(FIXTURES[3])
        self.assertIn("DEREG-RISK", r["flags"]); self.assertIn("ILLIQUID", r["flags"])
        self.assertLess(r["score"], 30)
    def test_strong_ranks_first(self):
        self.assertEqual(rank_subnets(FIXTURES)[0]["netuid"], 64)
    def test_brief_mentions_score(self):
        s = rank_subnets(FIXTURES)[0]
        self.assertIn(str(s["score"]), template_brief(s))
    def test_missing_fields_safe(self):
        self.assertGreaterEqual(score_subnet({"netuid": 1})["score"], 0)

if __name__ == "__main__":
    unittest.main()

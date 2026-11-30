import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from elo import delta


class EloTests(unittest.TestCase):
    def test_equal_rating_examples(self):
        for score,expected in [((2,0),24),((1,0),16),((2,1),16),((1,1),0),((0,2),-24)]:
            self.assertEqual(delta(*score),expected)

    def test_underdog_win_has_larger_update(self):
        self.assertAlmostEqual(delta(1,0,1500,1700),24.311901652734647)

    def test_draw_moves_unequal_ratings_toward_each_other(self):
        self.assertGreater(delta(1,1,1500,1700),0)
        self.assertAlmostEqual(delta(1,1,1500,1700),-delta(1,1,1700,1500))

    def test_invalid_score_is_rejected(self):
        with self.assertRaises(ValueError):delta(3,0)


if __name__=='__main__':unittest.main()

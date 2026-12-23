"""Checks for the chronological orientation and for training-only filtering."""
import unittest

import numpy as np
import pandas as pd

from live_pair import evaluate_margins
from pair_fit import differences, training_labels


class PairTests(unittest.TestCase):
    def setUp(self):
        self.a = pd.DataFrame(dict(start=[0, 2000, 5000, 6000, 9000, 12000, 15000, 20000],
                                   outcome=[1., 0., 0., 1., 1., 1., np.nan, 0.],
                                   choices=2, User=1, day=False, hour=False),
                              index=[1, 3, 6, 7, 10, 13, 14, 21])
        self.pairs = self.a.index.to_numpy().reshape(-1, 2)

    def test_training_orientation_and_disjoint_indices(self):
        p, y = training_labels(self.a, self.pairs)
        np.testing.assert_array_equal(y, [1., 0.])
        f = self.a[["start"]]/1000
        x = differences(self.a, p, f, True)
        np.testing.assert_allclose(x.start, [-2, -1])
        np.testing.assert_allclose(x.log_wait, np.log1p([2., 1.]))
        self.assertNotIn("log_wait", differences(self.a, p, f, False))
        with self.assertRaises(ValueError):
            differences(self.a, p[:, ::-1], f, True)

    def test_complete_pairs_include_equal_outcomes(self):
        scores = {"left": np.array([1., -1., 1., 1.]), "right": np.array([-1., 1., -1., -1.])}
        out = evaluate_margins(self.a, self.pairs, scores, [("left", "right")])
        d = out["contrasts"]["left-right"]
        self.assertEqual(d["complete"]["pairs"], 3)
        self.assertAlmostEqual(d["complete"]["macro"], 200/3)
        self.assertEqual(d["low"]["macro"], 50.)
        self.assertEqual(d["high"]["macro"], 75.)

    def test_invalid_score_is_not_a_tie(self):
        with self.assertRaises(ValueError):
            evaluate_margins(self.a, self.pairs, {"bad": np.full(4, np.nan)}, [])


if __name__ == "__main__":
    unittest.main()

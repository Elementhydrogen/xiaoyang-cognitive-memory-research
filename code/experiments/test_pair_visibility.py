"""Independent hand counts and every possible combination of retest states."""
from itertools import product
import unittest

import numpy as np

from pair_visibility import summarize


class VisibilityTest(unittest.TestCase):
    def test_two_students_with_different_denominators(self):
        rows = [(1, 1, np.nan, 1, 0), (1, 0, 1, .5, 1),
                (2, np.nan, 0, 0, 1), (2, 1, 0, 0, 1), (2, np.nan, 1, .5, 0)]
        u, y, z, a, b = np.array(rows).T
        r = summarize(u, y, z, a-b)
        keys = ["visibility", "recorded_error", "one_part", "complete_part",
                "low", "high", "complete", "changed"]
        np.testing.assert_allclose([r[k]["macro"] for k in keys],
                                   [100/3, 12.5, 100/6, -100/24, -700/24, 500/24, -25, 1900/24])
        np.testing.assert_allclose([r[k]["pooled"] for k in keys],
                                   [30, 0, 10, -10, -40, 10, -25, 80])

    def test_all_retest_states_and_ties(self):
        for y, z, a, b in product([0, 1, np.nan], [0, 1, np.nan], [0, .5, 1], [0, .5, 1]):
            r = summarize(*map(np.array, ([1], [y], [z], [a-b])))
            for name, test in [("visibility", np.isfinite), ("recorded_correct", lambda v: v == 0),
                               ("recorded_error", lambda v: v == 1)]:
                def chosen(p):
                    return p*test(y)+(1-p)*test(z)
                self.assertEqual(r[name]["macro"], 100*(chosen(a)-chosen(b)))
            self.assertEqual(r["complete"]["pairs"], int(np.isfinite(y) and np.isfinite(z)))

    def test_invalid_answer(self):
        with self.assertRaises(ValueError):
            summarize(*map(np.array, ([1], [2.], [1.], [1.])))


if __name__ == "__main__":
    unittest.main()

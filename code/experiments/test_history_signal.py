"""Synthetic timing, overlap, missing follow-up and resampling checks."""
import unittest

import numpy as np
import pandas as pd

from history_signal import bins, compare, prepare


def logs():
    return pd.DataFrame({
        "User": ["A"]*5, "factId": ["a"]*5, "Fact": ["f"]*5,
        "presentationStartTime": [0, 1000, 2000, 3602000, 90002000],
        "Number.Of.Alternatives": [1]*5, "Chapter.ID": [2]*5, "reactionTime": [2000]*5, "correct": [0,1,0,1,0]})


class HistorySignalTests(unittest.TestCase):
    def test_current_and_display_not_in_prior(self):
        f = logs()
        x = prepare(f)
        self.assertEqual(x.prior.tolist(), [False, True, True])
        self.assertEqual(x.attempt.tolist(), [2,3,4])
        self.assertEqual(x.eligible.tolist(), [True,True,False])
        self.assertEqual(x.middle.tolist(), [True,False,False])
        self.assertEqual(x.day.tolist(), [False,True,False])
        f.loc[0, "correct"] = 1
        f.loc[3:, "correct"] = 1-f.loc[3:, "correct"]
        y = prepare(f)
        self.assertEqual(x.prior.tolist(), y.prior.tolist())
        self.assertNotEqual(x.next_error.iloc[0], y.next_error.iloc[0])

    def test_missing_current_rt_retained_in_own_bin(self):
        f = logs()
        f.loc[2, "reactionTime"] = np.nan
        x = prepare(f)
        self.assertEqual(x.rt_bin.tolist(), [-1, 2, 2])
        self.assertEqual(x.attempt.tolist(), [2, 3, 4])

    def test_future_alias_does_not_remove_origin(self):
        f = logs()
        f.loc[3, "factId"] = "alias"
        x = prepare(f)
        self.assertEqual(x.attempt.tolist(), [2])
        self.assertFalse(x.eligible.iloc[0])

    def test_lag_boundaries(self):
        cuts = bins(pd.Series([3599.9, 3600, 86399.9, 86400]))
        self.assertLess(cuts[0], cuts[1])
        self.assertLess(cuts[2], cuts[3])

    def test_matched_weight_and_macro(self):
        rows = [("A", 1, True, 1)]*2 + [("A", 1, False, 0)]*4
        rows += [("B", 1, True, 0), ("B", 1, False, 1), ("B", 2, False, 1)]
        a = pd.DataFrame(rows, columns=["User", "attempt", "prior", "error"])
        r = compare(a, ["User", "attempt"], "error")
        self.assertEqual(r["matched_rows"], 8)
        self.assertEqual(r["overlap"], 3)
        self.assertAlmostEqual(r["diff_pp"], 100/3)
        self.assertEqual(r["macro_pp"], 0)
        self.assertTrue(r["sparse"])
        self.assertNotIn("ci95", r)

    def test_no_overlap(self):
        x = prepare(logs())
        for a in (x, x[x.prior], x.iloc[:0]):
            r = compare(a, ["User", "attempt"], "day")
            self.assertTrue(r["sparse"])
            self.assertEqual(r["matched_users"], 0)

    def test_cluster_draws(self):
        rows = [(i, k, k) for i in range(25) for k in (True, False) for _ in range(2)]
        a = pd.DataFrame(rows, columns=["User","prior","error"])
        r = compare(a, ["User"], "error")
        self.assertEqual(r["matched_users"], 25)
        self.assertFalse(r["sparse"])
        np.testing.assert_allclose(r["ci95"], [100,100])


if __name__ == "__main__":
    unittest.main()

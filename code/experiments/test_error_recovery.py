"""Synthetic tests for chronological histories, wait windows and overlap."""
import unittest

import pandas as pd

from error_recovery import add_bin, origins, summarize


def history(item, seconds, answers):
    return pd.DataFrame({"User": "u", "factId": item, "Fact": item,
                         "presentationStartTime": [1000*t for t in seconds],
                         "Number.Of.Alternatives": 1, "Chapter.ID": 0,
                         "reactionTime": 1200, "correct": answers})


def sample():
    # At attempt three, histories differ in correct run length (one vs two).
    return pd.concat([history("a", [0,10,20,120,180], [1,1,0,1,0]),
                      history("b", [0,10,30,110,170], [1,0,1,1,1])],
                     ignore_index=True)


class RecoveryTests(unittest.TestCase):
    def test_display_ignored_first_attempt_included_and_error_resets(self):
        x = history("a", [0,10,20,30,40,50], [0,0,1,1,0,1])
        a = origins(x)
        self.assertEqual(a.attempt.tolist(), [2,3,5])
        self.assertEqual(a.streak.tolist(), [1,2,1])
        self.assertEqual(a.errors.tolist(), [1,1,2])
        self.assertEqual(a.age.tolist(), [10,20,10])
        self.assertEqual(a.eligible.tolist(), [True,True,False])
        x.loc[0,"correct"] = 1
        pd.testing.assert_frame_equal(a, origins(x))

    def test_same_age_different_streak(self):
        row = summarize(origins(sample()))["one_correct"]["hour"]["paired"]
        self.assertEqual(row["matched_users"], 1)
        self.assertEqual(row["overlap"], 1)
        self.assertEqual(row["diff_pp"], 100.)
        self.assertTrue(row["sparse"])
        self.assertNotIn("ci95", row)

    def test_age_control_can_remove_all_support(self):
        x = sample()
        x.loc[3:4, "presentationStartTime"] += 500000
        row = summarize(origins(x))["one_correct"]["hour"]
        self.assertEqual(row["base"]["matched_rows"], 2)
        self.assertEqual(row["paired"]["matched_rows"], 0)

    def test_same_streak_different_age(self):
        x = pd.concat([history("a", [0,10,20,80], [0,0,1,0]),
                       history("b", [0,10,310,370], [0,0,1,1])])
        row = summarize(origins(x))["under_5min"]["hour"]["paired"]
        self.assertEqual(row["diff_pp"], 100.)
        self.assertEqual(row["left_gap_seconds"], 60.)

    def test_future_alias_only_invalidates_followup(self):
        x = history("a", [0,10,20,30,40], [0,0,1,1,0])
        x.loc[3,"factId"] = "b"
        a = origins(x)
        self.assertEqual(a.attempt.tolist(), [2])
        self.assertFalse(a.eligible.iloc[0])

    def test_exact_bin_boundaries(self):
        edges = pd.Series([299.9,300,3599.9,3600,86399.9,86400])
        for fine in (False, True):
            b = add_bin(edges, fine)
            self.assertTrue((b[::2] < b[1::2]).all())


if __name__ == "__main__":
    unittest.main()

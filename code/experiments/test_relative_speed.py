"""Synthetic controls for the two local speed baselines and origin-time features."""
import unittest

import numpy as np
import pandas as pd

from error_recovery import origins
from relative_speed import design, eligible, evaluate, sample as window_sample
from test_error_recovery import history


def sample():
    # Q's previous correct answer precedes its first error. The two background
    # windows are disjoint, with a fifth item exactly 30 minutes back in each.
    target = history("Q", [0, 2000, 2070, 4000], [1, 1, 0, 1])
    target["reactionTime"] = [1700, 250, 2100, 90000]
    rows = [target]
    for i in range(5):
        other = history(str(i), [i+1, 200+100*i, 2200+100*i], [1, 1, 1])
        other["reactionTime"] = [900, (i+1)*1000, (i+6)*1000]
        rows.append(other)
    return pd.concat(rows, ignore_index=True)


def extra(x, item, t, answer=1, ms=20000, choices=1):
    # Append an event, leaving chronology to the history constructor.
    row = history(item, [t], [answer])
    row["reactionTime"] = ms
    row["Number.Of.Alternatives"] = choices
    return pd.concat([x, row], ignore_index=True)


def target(x):
    a = eligible(x)
    return a.loc[(a.factId == "Q") & (a.User == "u")]


class RelativeSpeedTest(unittest.TestCase):
    def test_boundary_clipping_and_prior_success_before_miss(self):
        x = sample()
        a = target(x)
        self.assertEqual(len(a), 1)
        ref = origins(x)
        pd.testing.assert_frame_equal(a[ref.columns], ref)
        np.testing.assert_allclose(a[["now", "old", "bg_now", "bg_old"]].to_numpy(float),
                                   np.log([[60, .5, 8, 3]]))
        self.assertFalse(a.eligible.iloc[0])  # retained even with no follow-up
        for t in (200, 2200):
            y = x.copy()
            y.loc[y.presentationStartTime == t*1000, "presentationStartTime"] -= 1
            self.assertTrue(target(y).empty)

    def test_display_and_previous_correct_time(self):
        x = sample()
        self.assertTrue(target(x.drop(index=1)).empty)  # Q display must not serve as old
        self.assertTrue(target(x.drop(index=2)).empty)  # no prior miss
        for invalid in (np.nan, 0, -1):
            y = x.copy()
            y.loc[3, "reactionTime"] = invalid
            self.assertTrue(target(y).empty)
            # Do not skip the most recent correct answer in favour of an older valid one.
            self.assertTrue(target(extra(x, "Q", 3500, ms=invalid)).empty)
        a = target(extra(x, "Q", 3500, choices=4))
        self.assertEqual(len(a), 1)
        self.assertAlmostEqual(a.old.iloc[0], np.log(.5))

    def test_background_distinct_items_and_concurrent_exclusion(self):
        x = sample()
        # Make the fifth current background record ineligible in four ways.
        for field, replacement in (("correct", 0), ("reactionTime", np.nan),
                                   ("Number.Of.Alternatives", 4), ("User", "other")):
            y = x.copy()
            y.loc[y.presentationStartTime == 2200000, field] = replacement
            self.assertTrue(target(y).empty)
        # A second attempt on another item can't supply the missing fifth item.
        y = x.loc[x.presentationStartTime != 2200000]
        self.assertTrue(target(extra(y, "1", 3300)).empty)
        # Two different items issued simultaneously invalidate both as background.
        self.assertTrue(target(extra(x, "1", 2200)).empty)
        # A new item's display alone cannot fill the fifth spot.
        self.assertTrue(target(extra(y, "new", 3600)).empty)

    def test_recent_valid_distinct_background(self):
        x = extra(sample(), "0", 3300, ms=30000)
        # Oldest of 6,7,8,9,10 replaced by 30. A later missing time or
        # wrong answer must not replace the latest valid correct background.
        x = extra(extra(x, "0", 3400, ms=np.nan), "0", 3500, answer=0)
        self.assertAlmostEqual(target(x).bg_now.iloc[0], np.log(9))
        # A sixth distinct item displaces the least recent of the five.
        x = extra(extra(x, "sixth", 3600), "sixth", 3700, ms=15000)
        self.assertAlmostEqual(target(x).bg_now.iloc[0], np.log(10))

    def test_design_does_not_use_followup(self):
        x = sample()
        a = target(x)
        d = design(a)
        self.assertEqual(set(d), {"base", "current", "change", "adjusted", "full"})
        self.assertEqual(len(d["base"].columns), 7)
        self.assertEqual(len(d["full"].columns), 11)
        for key, expected in (("current", np.log(60)), ("change", np.log(120)),
                              ("adjusted", np.log(45))):
            self.assertEqual(len(d[key].columns), 8)
            self.assertAlmostEqual(d[key].iloc[0, -1], expected)
        for t, ans, ms, choices in [(4100, 1, 22000, 1), (100000, 0, 500, 4)]:
            b = target(extra(x, "Q", t, ans, ms, choices)).loc[a.index]
            self.assertTrue(b.eligible.iloc[0])
            updated = design(b)
            for key in d:
                pd.testing.assert_frame_equal(d[key], updated[key])


    def test_overlapping_followup_detected(self):
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            target(extra(sample(), "Q", 4010))

    def test_unfinished_background_at_either_anchor(self):
        for t in (2000, 4000):
            x = extra(sample(), "0", t-70, ms=70000)
            self.assertEqual(len(target(x)), 1)
            x = extra(sample(), "0", t-70, ms=70001)
            self.assertTrue(target(x).empty)

    def test_window_and_learner_weights(self):
        a = pd.concat([target(sample())]*3, ignore_index=True)
        a["User"] = ["u", "u", "v"]
        a["day"] = [True, True, False]
        a["next_error"] = [1., 1., np.nan]
        self.assertEqual(len(window_sample(a, "day")[0]), 2)
        x, y = window_sample(a, "enter_day")
        np.testing.assert_array_equal(y, [1., 1., 0.])
        fits = {}
        for key, frame in design(a).items():
            n = len(frame.columns)
            bias = np.log(3.) if key == "adjusted" else 0.
            fits[key] = dict(columns=list(frame), mean=[0.]*n, scale=[1.]*n,
                             weights=[bias]+[0.]*n)
        d = evaluate(x, y, fits)["contrasts"]["adjusted-base"]
        self.assertAlmostEqual(d["macro"], np.log(4/3)/2)
        self.assertAlmostEqual(d["micro"], np.log(8/9)/3)
        self.assertEqual(d["improved"], 1)


if __name__ == "__main__":
    unittest.main()

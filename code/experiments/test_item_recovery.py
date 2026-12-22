"""Independent checks of weighting, identification and support."""
import unittest

import pandas as pd

from item_recovery import contrast, origins
from test_error_recovery import history


def example():
    # Independent dummy-variable fit, with unbalanced arms and repeated learners.
    rows = [(0,0,1,0), (0,1,1,1), (0,2,1,1), (0,3,0,0),
            (1,0,0,1), (1,1,1,0), (1,3,0,0),
            (2,0,1,1), (2,1,0,1), (2,2,0,0), (2,3,1,0)]
    a = pd.DataFrame(rows, columns=["factId", "User", "recent", "next_error"])
    return a.assign(Fact=a.factId, chapter=1, attempt=3, errors=1, choices=1,
                    next_choices=1, gap_bin=2, streak=1, age=300-a.recent)


class ItemTests(unittest.TestCase):
    def test_weighting_and_fixed_effect(self):
        r = contrast(example())
        self.assertEqual(r["overlap"], 4)
        self.assertAlmostEqual(r["diff_pp"], 100/24)
        self.assertAlmostEqual(r["max_user_share"], 5/16)
        self.assertEqual(r["max_item_share"], .5)
        self.assertAlmostEqual(r["learner_adjusted"]["diff_pp"], -11800/659)
        self.assertAlmostEqual(r["learner_adjusted"]["remaining_fraction"], 4613/5212)

    def test_rematch_after_removing_cluster(self):
        r = contrast(example())
        for key, lo, hi, changes in [("leave_user_out", -25, 50, 2),
                                      ("leave_item_out", -100/6, 200/9, 1)]:
            self.assertAlmostEqual(r[key]["min_pp"], lo)
            self.assertAlmostEqual(r[key]["max_pp"], hi)
            self.assertEqual(r[key]["sign_changes"], changes)
            self.assertEqual(r[key]["undefined"], 0)

    def test_unique_pair_no_adjusted_estimate(self):
        a = example().iloc[[0,3]].copy()
        r = contrast(a)
        self.assertIsNone(r["learner_adjusted"]["diff_pp"])
        self.assertEqual(r["leave_item_out"]["undefined"], 1)
        self.assertEqual(r["leave_user_out"]["undefined"], 2)
        for key in ("factId", "Fact", "chapter", "attempt", "errors", "streak",
                    "choices", "next_choices", "gap_bin"):
            b = a.copy()
            b.loc[0, key] += 1
            self.assertEqual(contrast(b)["matched_rows"], 0, key)

    def test_duplicate_and_empty(self):
        a = example()
        self.assertEqual(contrast(a.iloc[:0])["overlap"], 0)
        with self.assertRaises(ValueError):
            contrast(pd.concat([a, a.iloc[[0]]]))

    def test_boundary_and_origin_keys(self):
        a = history("a", [0,10,309,90309], [1,0,1,0])
        b = history("a", [0,10,310,90310], [1,0,1,1]).assign(User="v")
        x = origins(pd.concat([b, a], ignore_index=True))
        r = contrast(x.loc[x.day])
        self.assertEqual(r["matched_rows"], 2)
        self.assertEqual(r["diff_pp"], 100.)

    def test_balanced_exposure_orthogonal_to_all_controls(self):
        import numpy as np
        from item_additive import estimate
        arm = np.array([0,1,1,0])
        r = estimate(arm, arm, np.array([0,0,1,1]), np.array([0,1,0,1]))
        self.assertEqual(r["joint"]["remaining_fraction"], 1.)
        self.assertEqual(r["joint"]["diff_pp"], 100.)

    def test_sparse_fit_against_dense_controls(self):
        import numpy as np
        from item_additive import additive
        a = example()
        a["layer"] = [0,1,0,1,0,0,1,1,1,0,1]
        r = additive(a, ["layer"], ["factId"], deletion=True)

        def dense(b):
            counts = b.groupby(["layer","recent"]).recent.transform("size")
            weight = counts.groupby(b.layer).transform("min") / counts
            controls = pd.get_dummies(b[["User","factId","layer"]].astype(str))
            design = np.column_stack([b.recent, controls])
            root = np.sqrt(weight.to_numpy())
            fit = np.linalg.lstsq(design * root[:,None], b.next_error * root, rcond=None)[0]
            return fit[0] * 100

        self.assertAlmostEqual(r["joint"]["diff_pp"], dense(a))
        for group, col in [("item", "factId"), ("user", "User")]:
            effects = [dense(a.loc[a[col] != v]) for v in a[col].unique()]
            check = r["leave_"+group+"_out"]
            self.assertEqual(check["undefined"], 0)
            self.assertAlmostEqual(check["min_pp"], min(effects))
            self.assertAlmostEqual(check["max_pp"], max(effects))

    def test_additive_unidentified_when_learners_define_arm(self):
        from item_additive import additive
        a = example().iloc[[0,3]]
        r = additive(a, ["chapter"], ["factId"], deletion=True)
        self.assertIsNone(r["joint"]["diff_pp"])
        self.assertEqual(r["item"]["remaining_fraction"], 1.)
        self.assertEqual(r["leave_user_out"]["undefined"], 2)
        self.assertEqual(r["leave_item_out"]["undefined"], 1)
        self.assertEqual(additive(a.iloc[:1], ["chapter"], ["factId"])["matched_rows"], 0)


if __name__ == "__main__":
    unittest.main()

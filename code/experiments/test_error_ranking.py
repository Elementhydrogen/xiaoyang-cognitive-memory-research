"""Independent hand-counted and scalar comparisons for paired retest ranking."""
from itertools import combinations
import unittest

import numpy as np
import pandas as pd

from error_ranking import NAMES, ranking


def evaluate(records, overlap=False):
    x = pd.DataFrame(records, columns="User factId Fact next_error start_ms base both".split())
    x.index = np.arange(len(x))*3+4
    x["gap"] = 1.
    x["bin"] = x["choices"] = x["next_choices"] = 1
    scores = np.column_stack([x["both" if k == "both" else "base"] for k in NAMES])
    return ranking(x, scores, "bin", overlap)


class RankingTest(unittest.TestCase):
    def test_user_weights_and_concordant_pairs(self):
        r = evaluate([(1, 1, "a", 1, 0, 2, 0), (1, 2, "b", 0, 0, 1, 1),
                      (2, 1, "a", 1, 0, 0, 2), (2, 2, "b", 0, 0, 1, 1),
                      (2, 3, "c", 0, 0, 1, 1)])
        a, b = r["discordant"], r["all"]
        self.assertEqual((a["pairs"], b["pairs"]), (3, 4))
        self.assertEqual(a["contrasts"]["both-base"]["macro"], 0)
        self.assertAlmostEqual(a["contrasts"]["both-base"]["pooled"], 100/3)
        self.assertAlmostEqual(b["contrasts"]["both-base"]["macro"], -100/6)
        self.assertEqual(b["contrasts"]["both-base"]["pooled"], 25)
        self.assertEqual(b["contrasts"]["both-base"]["swap_pooled"], 75)

    def test_identity_ties_and_strict_overlap(self):
        rows = [(1, 1, "a", 1, 0, 2, 3), (1, 1, "b", 0, 0, 2, 1),
                (1, 2, "a", 0, 0, 2, 1), (1, 3, "c", 0, 1000, 2, 1)]
        self.assertEqual(evaluate(rows, True)["discordant"]["pairs"], 0)
        d = evaluate(rows)["discordant"]
        self.assertEqual(d["pairs"], 1)
        self.assertEqual(d["contrasts"]["both-base"]["macro"], 50)
        self.assertEqual(evaluate(rows[:1]+rows[-1:])["all"]["contrasts"]["both-base"]["swap_macro"], 50)

    def test_chunk_boundary_and_strata(self):
        rng = np.random.default_rng(17)
        x = pd.DataFrame(dict(User=[1]*160, factId=np.arange(160)%41, Fact=np.arange(160)%53,
                              choices=[1]*150+[2]*10, next_choices=[1]*140+[2]*20,
                              bin=[1]*130+[2]*30, start_ms=np.arange(160)*10,
                              gap=1., next_error=np.arange(160)%2))
        z = rng.integers(0, 3, size=(len(x), len(NAMES)))
        got = ranking(x, z, "bin", True)
        keys = list(zip(x.choices, x.next_choices, x.bin))
        eligible = [(i, j) for i, j in combinations(range(len(x)), 2)
                    if keys[i] == keys[j] and i%41 != j%41 and i%53 != j%53 and j-i < 100]
        pairs = [(i, j) if i%2 else (j, i) for i, j in eligible if i%2 != j%2]
        self.assertEqual(got["all"]["pairs"], len(eligible))
        self.assertEqual(got["discordant"]["pairs"], len(pairs))
        for col, name in enumerate(NAMES):
            p = np.mean([.5 if z[i, col] == z[j, col] else float(z[i, col] > z[j, col])
                         for i, j in pairs])
            self.assertAlmostEqual(got["discordant"]["scores"][name]["macro"], 100*p)


if __name__ == "__main__":
    unittest.main()

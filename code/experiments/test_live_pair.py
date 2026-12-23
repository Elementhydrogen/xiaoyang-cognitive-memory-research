"""Synthetic chronological and partial-outcome checks."""
import json
import unittest

import numpy as np
import pandas as pd

from live_pair import ROOT, bounds, match, predictions, prepare
from test_error_recovery import history


def events(rows):
    return pd.DataFrame(rows, columns=["User", "factId", "Fact", "presentationStartTime", "tied"])


class LiveTest(unittest.TestCase):
    def test_cancel_on_any_presentation_and_on_alias(self):
        for item, text in [(1, "other"), (4, "a")]:
            x = events([(1, 1, "a", 0, False), (1, item, text, 50, False),
                        (1, 2, "b", 90, False), (1, 3, "c", 95, False)])
            choices = pd.Series({0: 1, 2: 1, 3: 1})
            self.assertEqual(match(x, choices, 600).tolist(), [[2, 3]])

    def test_tied_batch_cancels_without_entry(self):
        x = events([(1, 1, "a", 0, False), (1, 2, "b", 5, True),
                    (1, 1, "a", 5, True), (1, 3, "c", 10, False)])
        self.assertEqual(len(match(x, pd.Series([1]*4), 600)), 0)

    def test_wait_limit_identity_and_format(self):
        x = events([(1, 1, "a", 0, False), (1, 2, "b", 100, False),
                    (1, 3, "c", 600000, False), (2, 4, "d", 610000, False)])
        choices = pd.Series([1, 2, 1, 2])
        self.assertEqual(match(x, choices, 600).tolist(), [[0, 2]])
        x.loc[2, "presentationStartTime"] += 1
        self.assertEqual(len(match(x, choices, 600)), 0)

    def test_future_cannot_rewrite_pairs_or_scores(self):
        saved = json.loads((ROOT/"data/error_forecast.json").read_text())
        raw = pd.concat([history("a", [0, 10, 20], [1, 0, 1]),
                         history("b", [3, 13, 23], [1, 0, 1])], ignore_index=True)
        future = history("a", [30, 40], [0, 1])
        x, a = prepare(raw)
        y, b = prepare(pd.concat([raw, future], ignore_index=True))
        self.assertEqual(match(x, a.choices, 600).tolist(), [[4, 5]])
        self.assertEqual(match(y, b.choices, 600).tolist(), [[4, 5]])
        self.assertTrue(a.outcome.isna().all())
        self.assertEqual(b.outcome.iloc[0], 1.)
        for period in ("day", "hour"):
            old, new = predictions(a, saved, period), predictions(b, saved, period)
            for k in old:
                np.testing.assert_allclose(old[k], new[k].loc[a.index], rtol=0, atol=1e-12)

    def test_extremes_share_outcomes(self):
        lo, hi = bounds(np.array([0., .5, -1., 1., -1.]),
                        np.array([np.nan, 1., np.nan, np.nan, 0.]),
                        np.array([np.nan, np.nan, 1., np.nan, 1.]))
        np.testing.assert_array_equal(lo, [0., 0., 0., -1., 1.])
        np.testing.assert_array_equal(hi, [0., .5, 1., 1., 1.])


if __name__ == "__main__":
    unittest.main()

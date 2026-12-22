"""Use only synthetic data for the history and time boundaries."""
import unittest

import numpy as np
import pandas as pd

from cross_year_forecast import examples, matrix, train, forecast


def fixture():
    return pd.DataFrame(dict(User=['U']*6, factId=['A']*6, Fact=['x']*6,
                             presentationStartTime=np.arange(6)*60000,
                             Time=pd.date_range('2020-01-01', periods=6, freq='min'),
                             reactionTime=[1000, 1500, 2000, 2500, 3100, 1700],
                             correct=[1, 0, 1, 0, 1, 0], repetition=[1, 2, 3, 1, 2, 3],
                             **{"Number.Of.Alternatives": [1]*6}))


class ForecastTests(unittest.TestCase):
    def design(self, f, skip=1):
        b, _, _ = examples(f, skip)
        return matrix(b, "context")

    def test_current_and_future_labels_hidden(self):
        f = fixture()
        m = self.design(f)
        f.loc[3:, "correct"] = 1-f.loc[3:, "correct"]
        f.loc[3:, "reactionTime"] = 8000
        np.testing.assert_array_equal(m.iloc[0], self.design(f).iloc[0])
        self.assertFalse(m.iloc[1].equals(self.design(f).iloc[1]))
        pd.testing.assert_frame_equal(m.iloc[:1], self.design(f.iloc[:4]))

    def test_skip_display_but_retain_session_reset(self):
        f = fixture()
        m = self.design(f)
        self.assertEqual(len(m), 3)
        self.assertEqual(m.loc[0, 'errors'], np.log(2.))
        f.loc[0, 'correct'] = 0
        pd.testing.assert_frame_equal(m, self.design(f))
        strict = self.design(f, 2)
        f.loc[1, 'correct'] = 1
        self.assertEqual(len(strict), 2)
        pd.testing.assert_frame_equal(strict, self.design(f, 2))

    def test_tie_and_alias_do_not_rewrite_earlier_rows(self):
        for change in ("tie", "alias"):
            f = fixture()
            initial = self.design(f)
            if change == "tie":
                f.loc[5, 'presentationStartTime'] = f.loc[4, 'presentationStartTime']
            else:
                f.loc[4, 'factId'] = "other"
            pd.testing.assert_frame_equal(initial.iloc[:1], self.design(f))

    def test_freeze_same_start(self):
        a, b = fixture(), fixture()
        b["factId"], b["Fact"] = 'B', 'y'
        both = pd.concat([a, b], ignore_index=True)
        first = self.design(both)
        both.loc[3, "correct"] = 1
        pd.testing.assert_frame_equal(first.iloc[:2], self.design(both).iloc[:2])

    def test_training_only_standardization(self):
        m = self.design(fixture())
        fit = train(m, np.array([0., 1., 0.]))
        self.assertAlmostEqual(forecast(fit, m)[0], forecast(fit, m.iloc[:1])[0])


if __name__ == '__main__':
    unittest.main()

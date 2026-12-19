"""Unit and red-team verification tests for VIB Schema Discovery (XY-REV-2026-002 / P-W3).

Run via:
    python3 test_vib_schema_discovery.py
"""

from __future__ import annotations

import os
import random
import sys
import unittest

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PARENT_DIR = os.path.dirname(_THIS_DIR)
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

from neuro_sim.vib_schema_discovery import (  # noqa: E402
    VIBDiscoveryConfig,
    discover_schema_vib,
    evaluate_discovered_graph,
    simulate_pooled_cohort_observations,
)


class TestVIBSchemaDiscovery(unittest.TestCase):
    def test_co_observation_gate_blocks_sparse_hallucination(self) -> None:
        """Safeguard A: pairs with S_co < 30 MUST yield zero discovered edges."""
        rng = random.Random(101)
        # Only 20 sessions (< min_co_obs=30), even with strong artificial correlation
        obs = []
        for _ in range(20):
            base = rng.randint(0, 1)
            obs.append({i: base for i in range(12)})

        res = discover_schema_vib(
            obs, n_items=12, config=VIBDiscoveryConfig(min_co_obs=30)
        )
        self.assertEqual(len(res.discovered_edges), 0)
        self.assertEqual(res.median_co_obs, 0.0)

    def test_standard_world_blind_schema_recovery(self) -> None:
        """Blind VIB discovery from pooled public 0/1 outcomes recovers hidden schema structure."""
        obs, true_graph, true_schemas = simulate_pooled_cohort_observations(
            regime="standard",
            n_learners=160,
            n_items=60,
            n_schemas=6,
            world_seed=42,
            cohort_seed=2026,
            fatigue_prob=0.25,
            fatigue_drop_prob=0.35,
        )
        res = discover_schema_vib(
            obs,
            n_items=60,
            config=VIBDiscoveryConfig(min_co_obs=30, strip_common_mode=True),
        )
        metrics = evaluate_discovered_graph(
            res.discovered_edges, true_graph, true_schemas, n_items=60
        )

        # Informative eigenmodes pop cleanly above Marchenko-Pastur edge
        self.assertGreaterEqual(res.n_informative_modes, 3)
        # High precision & F1 on hidden schema structure (random baseline schema precision = 9/59 ~ 15.3%)
        self.assertGreater(metrics["schema_precision"], 0.85)
        self.assertGreater(metrics["schema_f1"], 0.65)
        # Strong recovery of underlying true graph edges (random baseline edge density ~ 5%)
        self.assertGreater(metrics["edge_recall"], 0.50)
        self.assertGreater(metrics["edge_f1"], 0.40)

    def test_flat_arbitrary_fatigue_hallucination_vs_common_mode_stripping(self) -> None:
        """Safeguard B: flat_arbitrary_facts + global session fatigue causes hallucination
        collapse when strip_common_mode=False, but < 2% FPR when strip_common_mode=True.
        """
        obs, true_graph, true_schemas = simulate_pooled_cohort_observations(
            regime="flat_arbitrary_facts",
            n_learners=180,
            n_items=60,
            n_schemas=6,
            world_seed=77,
            cohort_seed=3030,
            fatigue_prob=0.45,
            fatigue_drop_prob=0.55,
        )

        # 1. Ablation WITHOUT Rank-1 / session-fatigue stripping -> hallucinated eigenmode & fake edges
        res_naive = discover_schema_vib(
            obs,
            n_items=60,
            config=VIBDiscoveryConfig(
                min_co_obs=30,
                strip_common_mode=False,
                max_degree_cap=59,
            ),
        )
        metrics_naive = evaluate_discovered_graph(
            res_naive.discovered_edges, true_graph, true_schemas, n_items=60
        )

        # 2. Full VIB WITH Rank-1 / session-fatigue stripping + zero-oracle MP gate
        res_clean = discover_schema_vib(
            obs,
            n_items=60,
            config=VIBDiscoveryConfig(
                min_co_obs=30,
                strip_common_mode=True,
                max_degree_cap=59,
            ),
        )
        metrics_clean = evaluate_discovered_graph(
            res_clean.discovered_edges, true_graph, true_schemas, n_items=60
        )

        # Naive without common-mode stripping suffers global fatigue eigenvalue spike & hallucinated edges
        self.assertGreater(res_naive.leading_eigenvalue_raw, res_naive.mp_upper_edge * 1.35)
        self.assertGreaterEqual(res_naive.n_informative_modes, 1)
        self.assertGreater(len(res_naive.discovered_edges), 10)
        # Full safeguarded VIB strips the global fatigue mode and keeps false positive rate strictly < 2%
        self.assertEqual(res_clean.n_informative_modes, 0)
        self.assertLess(metrics_clean["false_positive_rate"], 0.02)
        self.assertLess(metrics_clean["total_edge_density"], 0.02)

    def test_synthetic_multiplicative_fatigue_rank1_peeling(self) -> None:
        """Verify session-centering + power-iteration Rank-1 peeling catches heterogeneous
        global fatigue, driving FPR from substantial hallucination down to < 2%.
        """
        rng = random.Random(909)
        n_items = 48
        n_sessions = 200
        # Heterogeneous item fatigue sensitivities (some items degrade much more when tired)
        sensitivities = [0.2 + 0.7 * (i / n_items) for i in range(n_items)]
        obs = []
        for _ in range(n_sessions):
            tired = 1.0 if rng.random() < 0.45 else 0.0
            sess = {}
            for i in range(n_items):
                p = 0.78 - tired * 0.55 * sensitivities[i]
                sess[i] = 1 if rng.random() < p else 0
            obs.append(sess)

        res_clean = discover_schema_vib(
            obs,
            n_items=n_items,
            config=VIBDiscoveryConfig(min_co_obs=30, strip_common_mode=True, max_degree_cap=47),
        )
        res_naive = discover_schema_vib(
            obs,
            n_items=n_items,
            config=VIBDiscoveryConfig(min_co_obs=30, strip_common_mode=False, max_degree_cap=47),
        )

        total_pairs = n_items * (n_items - 1) // 2
        fpr_clean = len(res_clean.discovered_edges) / total_pairs
        fpr_naive = len(res_naive.discovered_edges) / total_pairs
        self.assertGreater(res_naive.leading_eigenvalue_raw, res_naive.mp_upper_edge * 2.0)
        self.assertGreater(fpr_naive, 0.05)
        self.assertLess(fpr_clean, 0.02)


if __name__ == "__main__":
    unittest.main(verbosity=2)

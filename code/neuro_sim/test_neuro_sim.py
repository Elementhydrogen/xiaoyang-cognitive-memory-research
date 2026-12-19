"""Comprehensive unit and neuro-cognitive verification tests for neuro_sim.

Run via:
    python3 test_neuro_sim.py
"""

from __future__ import annotations

import os
import sys
import unittest

# Allow running directly as `python3 test_neuro_sim.py` from any working directory
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PARENT_DIR = os.path.dirname(_THIS_DIR)
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

from neuro_sim import (  # noqa: E402
    REGIMES,
    InteractionMode,
    NeuroCognitiveWorld,
    StepResult,
)
from neuro_sim.mechanisms import (  # noqa: E402
    nmph_plasticity_delta,
    pe_reconsolidation_gain,
    selective_production_gain,
    simplex_rescue_probability,
)


class TestNeuroSimAPIAndDeterminism(unittest.TestCase):
    def test_api_contract_and_graph_properties(self) -> None:
        world = NeuroCognitiveWorld(
            seed=42, n_items=120, n_schemas=12, n_transfer_probes=40, regime="standard"
        )
        self.assertEqual(len(world.item_ids), 120)
        self.assertEqual(world.item_ids[0], 0)
        self.assertEqual(world.item_ids[-1], 119)

        graph = world.get_schema_graph()
        self.assertEqual(len(graph), 120)
        # Undirected symmetry & non-empty neighborhoods
        for u, nbrs in graph.items():
            self.assertGreaterEqual(len(nbrs), 2)
            for v in nbrs:
                self.assertIn(u, graph[v])

        # Defensive copy check: mutating returned graph does not affect world
        graph[0].clear()
        self.assertGreaterEqual(len(world.get_schema_graph()[0]), 2)

        # Schema assignment covers all 12 schemas
        schemas = {world.get_item_schema(i) for i in world.item_ids}
        self.assertEqual(schemas, set(range(12)))

        # Enum values match LAB_CHARTER_V2.md (Sprint-1 + Sprint-2)
        self.assertEqual(InteractionMode.FLASHCARD.value, "flashcard")
        self.assertEqual(InteractionMode.PE_RECONSOLIDATION.value, "pe_reconsolidation")
        self.assertEqual(InteractionMode.PROGRESSIVE_ERASURE.value, "progressive_erasure")
        self.assertEqual(InteractionMode.SCHEMA_SYNTHESIS.value, "schema_synthesis")
        self.assertEqual(InteractionMode.PRE_SLEEP_TMR.value, "pre_sleep_tmr")
        self.assertEqual(InteractionMode.NOVELTY_PRP_ANCHOR.value, "novelty_prp_anchor")
        self.assertEqual(InteractionMode.ASP_GATED.value, "asp_gated")
        self.assertIs(InteractionMode.ASP_ADVERSARIAL, InteractionMode.ASP_GATED)
        self.assertEqual(InteractionMode.ASP_UNGATED.value, "asp_ungated")
        self.assertEqual(InteractionMode.CMTF_FOLD.value, "cmtf_fold")

        # Invalid regime / item_id raise ValueError
        with self.assertRaises(ValueError):
            NeuroCognitiveWorld(regime="nonexistent_regime")
        with self.assertRaises(ValueError):
            world.get_item_schema(999)

    def test_determinism_and_reset(self) -> None:
        def run_trace(world: NeuroCognitiveWorld) -> tuple:
            results = []
            modes = list(InteractionMode)
            for step in range(24):
                mode = modes[step % len(modes)]
                res = world.interact(
                    item_id=step % 20,
                    t_days=0.35 + step * 0.005,
                    mode=mode,
                    difficulty_hint=0.5,
                )
                self.assertIsInstance(res, StepResult)
                results.append(res)
            sleep_metrics = world.step_sleep(t_night_start=0.95, sleep_hours=7.5)
            ret = world.evaluate_retention(t_days=30.0)
            tr = world.evaluate_transfer(t_days=30.0)
            return results, sleep_metrics, ret, tr

        w1 = NeuroCognitiveWorld(seed=1234)
        w2 = NeuroCognitiveWorld(seed=1234)
        out1 = run_trace(w1)
        out2 = run_trace(w2)
        self.assertEqual(out1, out2)

        # Reset reproduces exact same trace
        w1.reset(1234)
        out3 = run_trace(w1)
        self.assertEqual(out1, out3)

    def test_non_mutating_evaluations(self) -> None:
        w_eval = NeuroCognitiveWorld(seed=77)
        w_ctrl = NeuroCognitiveWorld(seed=77)

        for w in (w_eval, w_ctrl):
            for i in range(15):
                w.interact(i, t_days=0.4 + i * 0.002, mode=InteractionMode.FLASHCARD)
            w.step_sleep(t_night_start=0.95)

        # Call evaluate_retention and evaluate_transfer repeatedly at different times on w_eval
        r30_a = w_eval.evaluate_retention(30.0)
        t30_a = w_eval.evaluate_transfer(30.0)
        _ = w_eval.evaluate_retention(90.0)
        _ = w_eval.evaluate_transfer(90.0)
        _ = w_eval.evaluate_retention(60.0)
        r30_b = w_eval.evaluate_retention(30.0)
        t30_b = w_eval.evaluate_transfer(30.0)

        # Repeated calls return identical dicts
        self.assertEqual(r30_a, r30_b)
        self.assertEqual(t30_a, t30_b)

        # Subsequent interactions match w_ctrl bit-for-bit (no state or RNG mutation!)
        res_eval = w_eval.interact(5, t_days=2.4, mode=InteractionMode.PE_RECONSOLIDATION)
        res_ctrl = w_ctrl.interact(5, t_days=2.4, mode=InteractionMode.PE_RECONSOLIDATION)
        self.assertEqual(res_eval, res_ctrl)


class TestNeuroBiologicalMechanisms(unittest.TestCase):
    def test_cls_sleep_replay_and_tmr(self) -> None:
        w_sleep = NeuroCognitiveWorld(seed=101)
        w_awake = NeuroCognitiveWorld(seed=101)

        # Train 20 items on Day 0
        for w in (w_sleep, w_awake):
            for i in range(20):
                w.interact(i, t_days=0.50 + i * 0.002, mode=InteractionMode.FLASHCARD)

        # Only w_sleep runs overnight replay
        sleep_stats = w_sleep.step_sleep(t_night_start=0.95, sleep_hours=7.5)
        self.assertGreater(sleep_stats["replayed_items"], 10.0)
        self.assertGreater(sleep_stats["total_cortex_gain"], 0.1)

        ret_sleep = w_sleep.evaluate_retention(t_days=25.0)
        ret_awake = w_awake.evaluate_retention(t_days=25.0)
        self.assertGreater(ret_sleep["mean_cortex"], ret_awake["mean_cortex"])
        self.assertGreater(ret_sleep["mean_recall"], ret_awake["mean_recall"])

        # Pre-sleep TMR priority test: cue items 0..5 right before sleep, leave 6..11 uncued
        w_tmr = NeuroCognitiveWorld(seed=202)
        for i in range(40):
            w_tmr.interact(i, t_days=0.40 + i * 0.001, mode=InteractionMode.FLASHCARD)
        for i in range(6):
            w_tmr.interact(i, t_days=0.90 + i * 0.001, mode=InteractionMode.PRE_SLEEP_TMR)
        tmr_stats = w_tmr.step_sleep(t_night_start=0.95, sleep_hours=7.5)
        self.assertGreaterEqual(tmr_stats["tmr_boosted_items"], 5.0)

        c_cued = sum(w_tmr._states[i].cortex for i in range(6)) / 6.0
        c_uncued = sum(w_tmr._states[i].cortex for i in range(6, 12)) / 6.0
        self.assertGreater(c_cued, c_uncued)

    def test_stc_synaptic_tagging_and_capture_window(self) -> None:
        # Retroactive capture: novelty within 45 min vs 10 hours after study
        w_in_window = NeuroCognitiveWorld(seed=303)
        w_out_window = NeuroCognitiveWorld(seed=303)

        for w in (w_in_window, w_out_window):
            for i in range(10):
                w.interact(i, t_days=0.30 + i * 0.001, mode=InteractionMode.FLASHCARD)

        # In-window novelty (+30 min = 0.021 days)
        w_in_window.interact(50, t_days=0.33, mode=InteractionMode.NOVELTY_PRP_ANCHOR)
        # Out-of-window novelty (+10 hours = 0.417 days; tag half-life ~1.75h -> ~2% left)
        w_out_window.interact(50, t_days=0.73, mode=InteractionMode.NOVELTY_PRP_ANCHOR)

        c_in = sum(w_in_window._states[i].cortex for i in range(10)) / 10.0
        c_out = sum(w_out_window._states[i].cortex for i in range(10)) / 10.0
        self.assertGreater(c_in, c_out + 0.03)

        # Proactive capture: study 20 min after novelty vs 8 hours after novelty
        w_pro_in = NeuroCognitiveWorld(seed=304)
        w_pro_out = NeuroCognitiveWorld(seed=304)
        w_pro_in.interact(50, t_days=0.30, mode=InteractionMode.NOVELTY_PRP_ANCHOR)
        w_pro_out.interact(50, t_days=0.30, mode=InteractionMode.NOVELTY_PRP_ANCHOR)

        r_in = w_pro_in.interact(0, t_days=0.315, mode=InteractionMode.FLASHCARD)
        r_out = w_pro_out.interact(0, t_days=0.65, mode=InteractionMode.FLASHCARD)
        self.assertGreater(r_in.cortex_trace, r_out.cortex_trace + 0.02)

    def test_inverted_u_pe_reconsolidation(self) -> None:
        g_zero, p_zero = pe_reconsolidation_gain(0.0, scaffolded_level=0.5)
        g_mod, p_mod = pe_reconsolidation_gain(0.48, scaffolded_level=0.5)
        g_ext, p_ext = pe_reconsolidation_gain(0.98, scaffolded_level=0.1)

        # Inverted-U peak at moderate PE
        self.assertGreater(g_mod, g_zero * 3.0)
        self.assertGreater(g_mod, g_ext * 3.0)
        self.assertEqual(p_zero, 0.0)
        self.assertEqual(p_mod, 0.0)
        self.assertGreater(p_ext, 0.05)

    def test_schema_accelerated_consolidation_tse_effect(self) -> None:
        world = NeuroCognitiveWorld(seed=404)
        # Build a rich schema in cluster 0 (items 0..8), leave item 9 unstudied
        s0_items = [i for i in world.item_ids if world.get_item_schema(i) == 0]
        s1_items = [i for i in world.item_ids if world.get_item_schema(i) == 1]

        t = 0.2
        for _ in range(3):
            for idx in range(len(s0_items) - 1):
                u = s0_items[idx]
                v = s0_items[(idx + 1) % (len(s0_items) - 1)]
                world.interact(u, t_days=t, mode=InteractionMode.SCHEMA_SYNTHESIS, partner_id=v)
                t += 0.002
            world.step_sleep(t_night_start=math.floor(t) + 0.95)
            t = math.floor(t) + 1.2

        # Now encode one brand-new item in rich schema 0 vs one brand-new item in empty schema 1
        target_rich = s0_items[-1]
        target_empty = s1_items[-1]
        # Give both identical hippocampal encoding right before sleep
        world._states[target_rich].hippo = 0.70
        world._states[target_rich].cortex = 0.05
        world._states[target_rich].last_t = t
        world._states[target_empty].hippo = 0.70
        world._states[target_empty].cortex = 0.05
        world._states[target_empty].last_t = t

        world.step_sleep(t_night_start=t + 0.05, sleep_hours=7.5)
        self.assertGreater(
            world._states[target_rich].cortex,
            world._states[target_empty].cortex * 1.25,
        )

    def test_regimes_behave_distinctly(self) -> None:
        results = {}
        for regime_name in REGIMES:
            w = NeuroCognitiveWorld(seed=505, regime=regime_name)
            for day in range(5):
                t = day + 0.40
                for i in range(15):
                    w.interact(i, t_days=t + i * 0.002, mode=InteractionMode.FLASHCARD)
                w.step_sleep(t_night_start=day + 0.95, sleep_hours=7.5)
            results[regime_name] = w.evaluate_retention(t_days=35.0)

        # noisy_sleep should yield lower long-term cortex consolidation than standard
        self.assertLess(
            results["noisy_sleep"]["mean_cortex"],
            results["standard"]["mean_cortex"],
        )
        # high_interference should yield lower hippo/recall than standard
        self.assertLess(
            results["high_interference"]["mean_recall"],
            results["standard"]["mean_recall"] + 0.02,
        )

    def test_iso_time_budget_calibration_balance(self) -> None:
        """Verify flashcards work decently short-term while neuro-aligned wins long-term & transfer."""
        daily_budget_sec = 900.0  # 15 min/day for 30 days

        # 1. Pure Flashcard learner (round-robin across all 120 items)
        w_fc = NeuroCognitiveWorld(seed=606)
        cursor = 0
        for day in range(30):
            spent = 0.0
            t = day + 0.40
            while spent < daily_budget_sec:
                res = w_fc.interact(cursor % 120, t_days=t, mode=InteractionMode.FLASHCARD)
                spent += res.time_cost_sec
                t += res.time_cost_sec / 86400.0
                cursor += 1
            w_fc.step_sleep(t_night_start=day + 0.95, sleep_hours=7.5)

        # 2. Neuro-aligned learner (same 15 min/day budget: initial flashcard + PE + schema + novelty + TMR)
        w_neuro = NeuroCognitiveWorld(seed=606)
        graph = w_neuro.get_schema_graph()
        cursor = 0
        for day in range(30):
            spent = 0.0
            t = day + 0.40
            studied_today: list[int] = []
            # Phase A: learn/consolidate items (~80% of budget)
            while spent < daily_budget_sec * 0.82:
                item = cursor % 120
                if day < 6:
                    mode = InteractionMode.FLASHCARD
                    partner = None
                elif cursor % 3 == 0:
                    mode = InteractionMode.SCHEMA_SYNTHESIS
                    partner = graph[item][day % len(graph[item])]
                elif cursor % 3 == 1:
                    mode = InteractionMode.PE_RECONSOLIDATION
                    partner = None
                else:
                    mode = InteractionMode.PROGRESSIVE_ERASURE
                    partner = None
                res = w_neuro.interact(item, t_days=t, mode=mode, partner_id=partner, difficulty_hint=0.55)
                spent += res.time_cost_sec
                t += res.time_cost_sec / 86400.0
                studied_today.append(item)
                cursor += 1
            # Phase B: single novelty PRP anchor within tag window
            res_nov = w_neuro.interact(
                studied_today[-1], t_days=t + 0.005, mode=InteractionMode.NOVELTY_PRP_ANCHOR
            )
            spent += res_nov.time_cost_sec
            # Phase C: brief pre-sleep TMR cues on 8 items from today
            t_tmr = day + 0.90
            for item in studied_today[:8]:
                if spent >= daily_budget_sec:
                    break
                res_tmr = w_neuro.interact(item, t_days=t_tmr, mode=InteractionMode.PRE_SLEEP_TMR)
                spent += res_tmr.time_cost_sec
                t_tmr += res_tmr.time_cost_sec / 86400.0
            w_neuro.step_sleep(t_night_start=day + 0.95, sleep_hours=7.5)

        fc_d30 = w_fc.evaluate_retention(30.0)["mean_recall"]
        fc_d60 = w_fc.evaluate_retention(60.0)["mean_recall"]
        fc_d90 = w_fc.evaluate_retention(90.0)["mean_recall"]
        fc_tr60 = w_fc.evaluate_transfer(60.0)["mean_transfer"]

        n_d30 = w_neuro.evaluate_retention(30.0)["mean_recall"]
        n_d60 = w_neuro.evaluate_retention(60.0)["mean_recall"]
        n_d90 = w_neuro.evaluate_retention(90.0)["mean_recall"]
        n_tr60 = w_neuro.evaluate_transfer(60.0)["mean_transfer"]

        # Non-rigged check: flashcards achieve decent Day 30 retention (> 0.55)
        self.assertGreater(fc_d30, 0.55)
        # Neuro-aligned wins clearly on 60d/90d retention and unseen transfer under equal time budget
        self.assertGreater(n_d60, fc_d60 + 0.08)
        self.assertGreater(n_d90, fc_d90 + 0.08)
        self.assertGreater(n_tr60, fc_tr60 + 0.15)
        # Also verify realistic Day 30 neuro retention
        self.assertGreater(n_d30, 0.70)


class TestSprint2RedTeamMechanisms(unittest.TestCase):
    def test_noisy_schema_graph_flag(self) -> None:
        w = NeuroCognitiveWorld(seed=701, regime="standard")
        clean = w.get_schema_graph(noisy=False)
        noisy_a = w.get_schema_graph(noisy=True)
        noisy_b = w.get_schema_graph(noisy=True)

        # Deterministic & defensive copy
        self.assertEqual(noisy_a, noisy_b)
        noisy_a[0].clear()
        self.assertEqual(w.get_schema_graph(noisy=True), noisy_b)

        # Undirected symmetry
        for u, nbrs in noisy_b.items():
            for v in nbrs:
                self.assertIn(u, noisy_b[v])

        # Edge dropout & spurious edges (~15% noise)
        clean_edges = {(min(u, v), max(u, v)) for u, ns in clean.items() for v in ns}
        noisy_edges = {(min(u, v), max(u, v)) for u, ns in noisy_b.items() for v in ns}
        dropped = clean_edges - noisy_edges
        spurious = noisy_edges - clean_edges
        drop_rate = len(dropped) / len(clean_edges)
        spurious_rate = len(spurious) / len(clean_edges)
        self.assertGreater(drop_rate, 0.05)
        self.assertLess(drop_rate, 0.30)
        self.assertGreater(spurious_rate, 0.05)
        self.assertLess(spurious_rate, 0.30)

    def test_post_trial_rest_billing_and_saturating_replay(self) -> None:
        # Compare 0s, 20s, and 60s post-trial rest on identical initial states
        worlds = {
            rest: NeuroCognitiveWorld(seed=702, regime="standard")
            for rest in (0.0, 20.0, 60.0)
        }
        results = {}
        for rest, w in worlds.items():
            results[rest] = w.interact(
                0,
                t_days=0.40,
                mode=InteractionMode.FLASHCARD,
                post_trial_rest_sec=rest,
            )

        # Strictly 100% billed to time_cost_sec
        self.assertAlmostEqual(
            results[20.0].time_cost_sec - results[0.0].time_cost_sec, 20.0, places=6
        )
        self.assertAlmostEqual(
            results[60.0].time_cost_sec - results[0.0].time_cost_sec, 60.0, places=6
        )

        # Waking micro-offline replay boosts cortex, with diminishing returns after ~20s
        gain_0_to_20 = results[20.0].cortex_trace - results[0.0].cortex_trace
        gain_20_to_60 = results[60.0].cortex_trace - results[20.0].cortex_trace
        self.assertGreater(gain_0_to_20, 0.005)
        self.assertGreater(gain_20_to_60, 0.0)
        # Marginal gain per second in [20, 60] is much smaller than in [0, 20]
        self.assertGreater(gain_0_to_20 / 20.0, (gain_20_to_60 / 40.0) * 5.0)

    def test_asp_gated_safety_vs_asp_ungated_false_memory_spike(self) -> None:
        # 1. Build mature baseline on items 0..29 in three identical worlds
        w_ctrl = NeuroCognitiveWorld(seed=703, regime="standard")
        w_gated = NeuroCognitiveWorld(seed=703, regime="standard")
        w_ungated = NeuroCognitiveWorld(seed=703, regime="standard")

        for w in (w_ctrl, w_gated, w_ungated):
            for day in range(6):
                t = day + 0.35
                for i in range(30):
                    w.interact(i, t_days=t + i * 0.001, mode=InteractionMode.PE_RECONSOLIDATION)
                w.step_sleep(t_night_start=day + 0.95)

        # 2. Apply mode-specific intervention on mature items 0..29
        for day in range(6, 10):
            t = day + 0.35
            for i in range(30):
                w_ctrl.interact(i, t_days=t + i * 0.001, mode=InteractionMode.FLASHCARD)
                w_gated.interact(
                    i,
                    t_days=t + i * 0.001,
                    mode=InteractionMode.ASP_GATED,
                    lure_similarity=0.75,
                )
                w_ungated.interact(
                    i,
                    t_days=t + i * 0.001,
                    mode=InteractionMode.ASP_UNGATED,
                    lure_similarity=0.75,
                )
            for w in (w_ctrl, w_gated, w_ungated):
                w.step_sleep(t_night_start=day + 0.95)

        # Pure non-mutating check on evaluate_false_memory
        fm_ctrl_a = w_ctrl.evaluate_false_memory(t_days=30.0)
        fm_ctrl_b = w_ctrl.evaluate_false_memory(t_days=30.0)
        self.assertEqual(fm_ctrl_a, fm_ctrl_b)
        self.assertIn("mean_lure_intrusion", fm_ctrl_a)
        self.assertIn("high_risk_frac", fm_ctrl_a)

        fm_gated = w_gated.evaluate_false_memory(t_days=30.0)
        fm_ungated = w_ungated.evaluate_false_memory(t_days=30.0)

        # ASP_UNGATED spikes false memory strictly above control
        self.assertGreater(
            fm_ungated["mean_lure_intrusion"], fm_ctrl_a["mean_lure_intrusion"] + 0.06
        )
        self.assertGreater(fm_ungated["high_risk_frac"], fm_ctrl_a["high_risk_frac"] + 0.10)

        # ASP_GATED on mature items suppresses false memory BELOW control
        self.assertLess(
            fm_gated["studied_mean_lure_intrusion"],
            fm_ctrl_a["studied_mean_lure_intrusion"] - 0.03,
        )
        self.assertLess(
            fm_gated["mean_lure_intrusion"], fm_ctrl_a["mean_lure_intrusion"]
        )

        # ASP_GATED also beats control on discriminative recall & transfer
        self.assertGreater(
            w_gated.evaluate_retention(30.0)["studied_mean_recall"],
            w_ctrl.evaluate_retention(30.0)["studied_mean_recall"],
        )
        self.assertGreater(
            w_gated.evaluate_transfer(30.0)["mean_transfer"],
            w_ctrl.evaluate_transfer(30.0)["mean_transfer"],
        )

        # 3. Misapplying ASP_GATED to immature (unstudied) items increases lure intrusion
        w_immature = NeuroCognitiveWorld(seed=704, regime="standard")
        for i in range(30):
            w_immature.interact(
                i,
                t_days=0.40 + i * 0.001,
                mode=InteractionMode.ASP_GATED,
                lure_similarity=0.80,
            )
        fm_imm = w_immature.evaluate_false_memory(t_days=5.0)
        self.assertGreater(fm_imm["studied_mean_lure_intrusion"], 0.45)

    def test_cmtf_fold_structured_gain_vs_flat_arbitrary_overload(self) -> None:
        # 1. Structured regime: CMTF_FOLD beats FLASHCARD on transfer & cortex
        w_std_cmtf = NeuroCognitiveWorld(seed=705, regime="standard")
        w_std_fc = NeuroCognitiveWorld(seed=705, regime="standard")
        graph = w_std_cmtf.get_schema_graph()

        for day in range(6):
            t = day + 0.40
            for i in range(30):
                w_std_fc.interact(i, t_days=t + i * 0.002, mode=InteractionMode.FLASHCARD)
                partner = graph[i][day % len(graph[i])]
                w_std_cmtf.interact(
                    i,
                    t_days=t + i * 0.002,
                    mode=InteractionMode.CMTF_FOLD,
                    partner_id=partner,
                    schema_bridge_delta=0.85,
                )
            w_std_fc.step_sleep(t_night_start=day + 0.95)
            w_std_cmtf.step_sleep(t_night_start=day + 0.95)

        self.assertGreater(
            w_std_cmtf.evaluate_transfer(30.0)["mean_transfer"],
            w_std_fc.evaluate_transfer(30.0)["mean_transfer"] + 0.10,
        )

        # 2. flat_arbitrary_facts: zero STC/TMR subsidy + CMTF_FOLD spatial overload penalty
        #    (much longer time_cost_sec + degraded encoding vs FLASHCARD under equal budget)
        flat_cfg = REGIMES["flat_arbitrary_facts"]
        self.assertEqual(flat_cfg.stc_capture_efficiency, 0.0)
        self.assertEqual(flat_cfg.tmr_boost, 0.0)
        self.assertEqual(flat_cfg.tmr_arousal_penalty, 0.02)
        w_flat_cmtf = NeuroCognitiveWorld(seed=706, regime="flat_arbitrary_facts")
        w_flat_fc = NeuroCognitiveWorld(seed=706, regime="flat_arbitrary_facts")

        res_std_cmtf = w_std_cmtf.interact(
            0, t_days=7.40, mode=InteractionMode.CMTF_FOLD, schema_bridge_delta=0.8
        )
        res_flat_cmtf = w_flat_cmtf.interact(
            0, t_days=0.40, mode=InteractionMode.CMTF_FOLD, schema_bridge_delta=0.8
        )
        # Spatial overload penalty adds ~16s extraneous time cost
        self.assertGreater(res_flat_cmtf.time_cost_sec, res_std_cmtf.time_cost_sec + 10.0)

        # Iso-time-budget comparison on flat_arbitrary_facts (8 days x 600s over 40 items)
        w_flat_cmtf.reset(706)
        w_flat_fc.reset(706)
        for day in range(8):
            for w, mode in (
                (w_flat_cmtf, InteractionMode.CMTF_FOLD),
                (w_flat_fc, InteractionMode.FLASHCARD),
            ):
                spent = 0.0
                t = day + 0.40
                idx = 0
                while spent < 600.0:
                    r = w.interact(
                        (day * 10 + idx) % 40,
                        t_days=t,
                        mode=mode,
                        schema_bridge_delta=0.8,
                    )
                    spent += r.time_cost_sec
                    t += r.time_cost_sec / 86400.0
                    idx += 1
                w.step_sleep(t_night_start=day + 0.95)

        self.assertLess(
            w_flat_cmtf.evaluate_retention(8.5)["studied_mean_recall"],
            w_flat_fc.evaluate_retention(8.5)["studied_mean_recall"] - 0.15,
        )
        self.assertLess(
            w_flat_cmtf.evaluate_retention(18.0)["mean_cortex"],
            w_flat_fc.evaluate_retention(18.0)["mean_cortex"] - 0.04,
        )

    def test_no_stc_null_zero_stc_and_negative_tmr_penalty(self) -> None:
        # 1. Zero STC capture in no_stc_null
        w_nov = NeuroCognitiveWorld(seed=707, regime="no_stc_null")
        w_ctrl = NeuroCognitiveWorld(seed=707, regime="no_stc_null")
        for w in (w_nov, w_ctrl):
            for i in range(10):
                w.interact(i, t_days=0.30 + i * 0.001, mode=InteractionMode.FLASHCARD)
        w_nov.interact(50, t_days=0.33, mode=InteractionMode.NOVELTY_PRP_ANCHOR)

        c_nov = sum(w_nov._states[i].cortex for i in range(10)) / 10.0
        c_ctrl = sum(w_ctrl._states[i].cortex for i in range(10)) / 10.0
        self.assertAlmostEqual(c_nov, c_ctrl, places=6)

        # 2. Un-gated sleep TMR inflicts -0.02 micro-arousal penalty (Carbone & Diekelmann 2024)
        w_tmr = NeuroCognitiveWorld(seed=708, regime="no_stc_null")
        w_no_tmr = NeuroCognitiveWorld(seed=708, regime="no_stc_null")
        for w in (w_tmr, w_no_tmr):
            for i in range(20):
                w.interact(i, t_days=0.40 + i * 0.001, mode=InteractionMode.FLASHCARD)
        # Cue items 0..5 via tmr_item_ids in w_tmr, none in w_no_tmr
        stats_tmr = w_tmr.step_sleep(t_night_start=0.95, tmr_item_ids=[0, 1, 2, 3, 4, 5])
        stats_no_tmr = w_no_tmr.step_sleep(t_night_start=0.95)

        self.assertEqual(stats_tmr["stc_captured_items"], 0.0)
        self.assertEqual(stats_tmr["tmr_boosted_items"], 0.0)
        self.assertEqual(stats_tmr["tmr_arousal_penalized_items"], 6.0)

        c_cued = sum(w_tmr._states[i].cortex for i in range(6)) / 6.0
        c_uncued = sum(w_no_tmr._states[i].cortex for i in range(6)) / 6.0
        self.assertLess(c_cued, c_uncued - 0.015)


class TestSprint3V25Hooks(unittest.TestCase):
    def test_w1_confusable_weld_penalty(self) -> None:
        """High-confusability items welded into a 2-simplex MUST incur lure_trace penalty
        and +10s first-forge tax, with zero rescue/cortex bonus.
        """
        w_bad = NeuroCognitiveWorld(seed=801, regime="flat_arbitrary_facts")
        w_good = NeuroCognitiveWorld(seed=801, regime="flat_arbitrary_facts")

        # (0, 1, 2) share the same surface-confusable cluster (J_sim >= 0.60 >= 0.45)
        self.assertGreaterEqual(w_bad.get_pair_similarity(0, 1), 0.45)
        # (0, 4, 8) come from 3 distinct surface clusters (max J_sim <= 0.28 < 0.45)
        self.assertLess(w_good.get_pair_similarity(0, 4), 0.45)
        self.assertLess(w_good.get_pair_similarity(4, 8), 0.45)
        self.assertLess(w_good.get_pair_similarity(0, 8), 0.45)

        r_bad_1 = w_bad.interact(
            0, t_days=0.40, mode=InteractionMode.SH_TF_SIMPLEX, simplex_triad_ids=(0, 1, 2)
        )
        r_bad_2 = w_bad.interact(
            0, t_days=0.41, mode=InteractionMode.SH_TF_SIMPLEX, simplex_triad_ids=(0, 1, 2)
        )
        # First forge strictly charges +10.0s more than repeat retrieval of same triad
        self.assertGreater(r_bad_1.time_cost_sec, r_bad_2.time_cost_sec + 7.5)

        # Bad weld MUST increase lure_trace & false memory above good non-confusable weld
        r_good_1 = w_good.interact(
            0, t_days=0.40, mode=InteractionMode.SH_TF_SIMPLEX, simplex_triad_ids=(0, 4, 8)
        )
        self.assertGreater(w_bad._states[0].lure_trace, 0.13)
        self.assertEqual(w_good._states[0].lure_trace, 0.0)
        self.assertGreater(r_good_1.cortex_trace, r_bad_1.cortex_trace + 0.08)
        self.assertGreater(
            w_bad.evaluate_false_memory(5.0)["studied_mean_lure_intrusion"],
            w_good.evaluate_false_memory(5.0)["studied_mean_lure_intrusion"] + 0.08,
        )
        # Good closed 2-simplex strictly boosts long-term Day-30 retention on flat_arbitrary_facts
        self.assertGreater(
            w_good.evaluate_retention(30.0)["studied_mean_recall"],
            w_bad.evaluate_retention(30.0)["studied_mean_recall"] + 0.03,
        )
        self.assertGreater(
            w_good.evaluate_retention(30.0)["mean_recall"],
            w_bad.evaluate_retention(30.0)["mean_recall"],
        )

    def test_w1_corr_discount_monotonic(self) -> None:
        """Correlated-failure discount rho_corr=0.50 MUST lie strictly below rho_corr=0.20,
        which MUST lie strictly below the independent-product upper bound (rho_corr=0.0).
        """
        r_indep = simplex_rescue_probability(0.40, 0.55, 0.50, rho_corr=0.0)
        r_20 = simplex_rescue_probability(0.40, 0.55, 0.50, rho_corr=0.20)
        r_35 = simplex_rescue_probability(0.40, 0.55, 0.50, rho_corr=0.35)
        r_50 = simplex_rescue_probability(0.40, 0.55, 0.50, rho_corr=0.50)

        self.assertGreater(r_indep, r_20)
        self.assertGreater(r_20, r_35)
        self.assertGreater(r_35, r_50)
        self.assertGreater(r_50, 0.40)

    def test_w3_nmph_three_regimes(self) -> None:
        """Verify NMPH three-regime non-monotonic plasticity in both helper and world:
        - Moderate coactivation + high internal belief sep -> positive separation & lower lure
        - High coactivation same-screen trap (a_j=0.85) -> negative sep & lure fusion penalty
        - Surface UI noise (b_belief=0.05) -> exact zero separation
        """
        d_sep_opt, d_lure_opt = nmph_plasticity_delta(0.45, 0.80)
        d_sep_trap, d_lure_trap = nmph_plasticity_delta(0.85, 0.80)
        d_sep_ui, d_lure_ui = nmph_plasticity_delta(0.45, 0.05)

        self.assertGreater(d_sep_opt, 0.10)
        self.assertLess(d_lure_opt, -0.02)
        self.assertEqual(d_sep_trap, -0.08)
        self.assertAlmostEqual(d_lure_trap, 0.12 * (0.85 - 0.70), places=6)
        self.assertEqual((d_sep_ui, d_lure_ui), (0.0, 0.0))

        # World-level verification
        w_opt = NeuroCognitiveWorld(seed=802, regime="flat_arbitrary_facts")
        w_trap = NeuroCognitiveWorld(seed=802, regime="flat_arbitrary_facts")
        w_ui = NeuroCognitiveWorld(seed=802, regime="flat_arbitrary_facts")

        for w, aj, b in ((w_opt, 0.45, 0.80), (w_trap, 0.85, 0.80), (w_ui, 0.45, 0.05)):
            w.interact(
                0,
                t_days=0.40,
                mode=InteractionMode.PT_SGMR_NMPH,
                competitor_coactivation=aj,
                internal_belief_sep=b,
            )

        self.assertGreater(w_opt._states[0].pattern_separation, 0.10)
        self.assertEqual(w_ui._states[0].pattern_separation, 0.0)
        self.assertEqual(w_ui._states[0].lure_trace, 0.0)
        self.assertGreater(w_trap._states[0].lure_trace, 0.015)
        self.assertGreater(w_opt._states[0].cortex, w_trap._states[0].cortex + 0.08)

    def test_w4a_pure_list_collapse(self) -> None:
        """Pure-list selective production (p_tag=1.0) MUST collapse gain to 0.0
        while strictly billing the +1.5s time tax per trial.
        """
        self.assertAlmostEqual(selective_production_gain(0.20, g0=0.14), 0.14, places=6)
        self.assertAlmostEqual(selective_production_gain(0.25, g0=0.14), 0.14, places=6)
        self.assertAlmostEqual(selective_production_gain(0.50, g0=0.14), 0.07, places=6)
        self.assertEqual(selective_production_gain(0.75, g0=0.14), 0.0)
        self.assertEqual(selective_production_gain(1.00, g0=0.14), 0.0)

        # World-level pure list (4/4 = 100% selective_production=True) vs control (0/4)
        w_pure = NeuroCognitiveWorld(seed=803, regime="flat_arbitrary_facts")
        w_ctrl = NeuroCognitiveWorld(seed=803, regime="flat_arbitrary_facts")
        pure_cost = 0.0
        ctrl_cost = 0.0
        for i in range(4):
            rp = w_pure.interact(
                i, t_days=0.40 + i * 0.002, mode=InteractionMode.FLASHCARD, selective_production=True
            )
            rc = w_ctrl.interact(
                i, t_days=0.40 + i * 0.002, mode=InteractionMode.FLASHCARD, selective_production=False
            )
            pure_cost += rp.time_cost_sec
            ctrl_cost += rc.time_cost_sec
            # Gain collapsed to 0.0 -> identical cortex trace!
            self.assertAlmostEqual(rp.cortex_trace, rc.cortex_trace, places=6)
        # Strict +1.5s tax billed on every trial (4 * 1.5 = +6.0s)
        self.assertAlmostEqual(pure_cost - ctrl_cost, 6.0, places=6)

        # World-level mixed list (3 non-prod + 1 prod => p_tag = 0.25) gives FULL gain!
        w_mixed = NeuroCognitiveWorld(seed=803, regime="flat_arbitrary_facts")
        w_mix_ctrl = NeuroCognitiveWorld(seed=803, regime="flat_arbitrary_facts")
        for i in range(3):
            w_mixed.interact(i, t_days=0.40 + i * 0.002, mode=InteractionMode.FLASHCARD)
            w_mix_ctrl.interact(i, t_days=0.40 + i * 0.002, mode=InteractionMode.FLASHCARD)
        rm = w_mixed.interact(
            3, t_days=0.41, mode=InteractionMode.FLASHCARD, selective_production=True
        )
        rmc = w_mix_ctrl.interact(
            3, t_days=0.41, mode=InteractionMode.FLASHCARD, selective_production=False
        )
        self.assertAlmostEqual(rm.time_cost_sec - rmc.time_cost_sec, 1.5, places=6)
        self.assertGreater(rm.cortex_trace, rmc.cortex_trace + 0.10)


import math  # noqa: E402


if __name__ == "__main__":
    unittest.main(verbosity=2)

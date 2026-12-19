"""Zero-Leakage Adapter between Xiaoyang-2.0 Paradigm Router and lab/neuro_sim.

Eliminates #75 cross-group contract drift by mapping XiaoyangV2Router decisions
1:1 onto `xiaoyang_institute/lab/LAB_CHARTER_V2.md` Sprint-2 API (`InteractionMode`,
`interact(...)`, `get_schema_graph(noisy=True)`), while strictly stripping ALL
latent oracle fields (`hippo_trace`, `cortex_trace`, `tag_strength`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from paradigm_v2_router import (
    InteractionModeV2,
    NoisyGraphStats,
    ParadigmActionV2,
    PublicItemTelemetry,
    XiaoyangV2Router,
)


FORBIDDEN_ORACLE_FIELDS = frozenset({"hippo_trace", "cortex_trace", "tag_strength"})


@dataclass(frozen=True)
class PublicStepObservation:
    """Sanitized public observation extracted from lab/neuro_sim StepResult."""

    item_id: int
    recalled: bool
    rating: int
    rt_ms: float
    time_cost_sec: float
    prediction_error: float


def sanitize_step_result(step_result: Any) -> PublicStepObservation:
    """Strip all latent oracle fields (hippo_trace, cortex_trace, tag_strength)."""
    return PublicStepObservation(
        item_id=int(step_result.item_id),
        recalled=bool(step_result.recalled),
        rating=int(step_result.rating),
        rt_ms=float(step_result.rt_ms),
        time_cost_sec=float(step_result.time_cost_sec),
        prediction_error=float(step_result.prediction_error),
    )


def compute_cluster_graph_stats(
    noisy_graph: Dict[int, List[int]],
    cluster_item_ids: List[int],
    has_continuous_axes: bool = False,
) -> NoisyGraphStats:
    """Compute NoisyGraphStats solely from public `get_schema_graph(noisy=True)`."""
    if not cluster_item_ids:
        return NoisyGraphStats(0.0, 0.0, False, 0)
    node_set = set(cluster_item_ids)
    adj: Dict[int, set[int]] = {
        u: {v for v in noisy_graph.get(u, []) if v in node_set and v != u}
        for u in cluster_item_ids
    }
    mean_deg = sum(len(nbrs) for nbrs in adj.values()) / len(cluster_item_ids)

    # Local clustering coefficient averaged across nodes in the cluster
    clust_vals: List[float] = []
    for u, nbrs in adj.items():
        k = len(nbrs)
        if k < 2:
            clust_vals.append(0.0)
            continue
        nbr_list = list(nbrs)
        tri = 0
        for i in range(k):
            for j in range(i + 1, k):
                if nbr_list[j] in adj.get(nbr_list[i], set()):
                    tri += 1
        clust_vals.append(2.0 * tri / (k * (k - 1)))
    mean_clust = sum(clust_vals) / len(clust_vals)

    return NoisyGraphStats(
        mean_degree=round(mean_deg, 4),
        clustering_coeff=round(mean_clust, 4),
        has_continuous_axes=has_continuous_axes,
        node_count=len(cluster_item_ids),
    )


def to_lab_interact_kwargs(
    action: ParadigmActionV2,
    t_days: float,
    partner_id: Optional[int] = None,
    mode_enum_cls: Optional[Any] = None,
) -> Dict[str, Any]:
    """Convert ParadigmActionV2 into exact kwargs for `NeuroCognitiveWorld.interact(...)`.

    If `mode_enum_cls` (e.g. `neuro_sim.InteractionMode`) is provided, coerces
    `mode` to that enum via its canonical Sprint-2 string value (`asp_gated`,
    `cmtf_fold`, `progressive_erasure`, `pe_reconsolidation`, `flashcard`).
    """
    mode_val: Any = (
        mode_enum_cls(action.mode.value) if mode_enum_cls is not None else action.mode.value
    )
    difficulty_hint = (
        action.pser_erasure_entropy
        if action.mode == InteractionModeV2.PROGRESSIVE_ERASURE
        else (action.perd_target_pe if action.perd_target_pe > 0 else 0.5)
    )
    schema_bridge_delta = 0.25 if action.cmtf_fold_triggered else (
        0.12 if action.mode == InteractionModeV2.CMTF_FOLD else 0.0
    )
    return {
        "item_id": int(action.item_id) if action.item_id.isdigit() else action.item_id,
        "t_days": float(t_days),
        "mode": mode_val,
        "partner_id": partner_id,
        "difficulty_hint": float(difficulty_hint),
        "lure_similarity": float(action.asp_lure_similarity),
        "schema_bridge_delta": float(schema_bridge_delta),
        "post_trial_rest_sec": float(action.post_trial_rest_sec),
    }


def step_world_with_router(
    world: Any,
    router: XiaoyangV2Router,
    item: PublicItemTelemetry,
    graph_stats: NoisyGraphStats,
    t_days: float,
    mode_enum_cls: Any,
    partner_id: Optional[int] = None,
    candidate_lure_ids: Optional[List[str]] = None,
) -> Optional[PublicStepObservation]:
    """Execute one zero-leakage closed-loop step against a lab NeuroCognitiveWorld."""
    action = router.select_action(item, graph_stats, candidate_lure_ids=candidate_lure_ids)
    if action is None:
        return None
    kwargs = to_lab_interact_kwargs(
        action, t_days=t_days, partner_id=partner_id, mode_enum_cls=mode_enum_cls
    )
    raw_res = world.interact(**kwargs)
    obs = sanitize_step_result(raw_res)
    router.record_public_outcome(item, recalled=obs.recalled, rt_ms=obs.rt_ms)
    return obs

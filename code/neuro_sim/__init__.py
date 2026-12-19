"""Standalone neuro-cognitive dynamics simulator (CLS + STC + PE + Schema).

Public API contract (LAB_CHARTER_V2.md):
    - InteractionMode
    - StepResult
    - NeuroCognitiveWorld
"""

from .mechanisms import REGIMES, RegimeConfig
from .schema_graph import ItemSpec, SchemaKnowledgeGraph, TransferProbe
from .world import InteractionMode, NeuroCognitiveWorld, StepResult

__all__ = [
    "InteractionMode",
    "StepResult",
    "NeuroCognitiveWorld",
    "REGIMES",
    "RegimeConfig",
    "ItemSpec",
    "SchemaKnowledgeGraph",
    "TransferProbe",
]

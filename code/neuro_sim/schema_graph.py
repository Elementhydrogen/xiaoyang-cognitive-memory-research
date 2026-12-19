"""Schema knowledge graph and held-out unseen transfer probes.

Generates a deterministic semantic structure of concepts organized into schema
clusters, with both intra-schema relational edges and cross-schema bridge edges,
plus held-out compositional/analogical transfer probes that are never directly
trained as single Q->A items.
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class ItemSpec:
    """Static intrinsic properties of a concept/item."""

    item_id: int
    schema_id: int
    intrinsic_difficulty: float  # in [0.25, 0.85]
    novelty_affinity: float      # in [0.8, 1.2], individual sensitivity to novelty/PE


@dataclass(frozen=True)
class TransferProbe:
    """Held-out unseen relational transfer probe.

    Evaluates compositional or analogical generalization across 2-3 constituent
    items and the relational edges connecting them. Never directly studied.
    """

    probe_id: int
    probe_type: str              # "within_schema" or "cross_schema"
    source_items: tuple[int, ...]
    schema_ids: tuple[int, ...]
    required_edges: tuple[tuple[int, int], ...]
    difficulty: float            # in [0.35, 0.75]


def canonical_edge(u: int, v: int) -> tuple[int, int]:
    """Return canonical undirected edge key (min, max)."""
    return (u, v) if u < v else (v, u)


class SchemaKnowledgeGraph:
    """Deterministic semantic graph of items, schema clusters, edges, and probes."""

    def __init__(
        self,
        n_items: int,
        n_schemas: int,
        n_transfer_probes: int,
        rng: random.Random,
        flat_arbitrary: bool = False,
    ) -> None:
        if n_items < 2:
            raise ValueError("n_items must be >= 2")
        if n_schemas < 1 or n_schemas > n_items:
            raise ValueError("n_schemas must be in [1, n_items]")
        if n_transfer_probes < 0:
            raise ValueError("n_transfer_probes must be >= 0")

        self.n_items = n_items
        self.n_schemas = n_schemas
        self.n_transfer_probes = n_transfer_probes
        self.flat_arbitrary = flat_arbitrary

        self.items: list[ItemSpec] = []
        self.schema_to_items: dict[int, list[int]] = {s: [] for s in range(n_schemas)}
        self.adjacency: dict[int, list[int]] = {i: [] for i in range(n_items)}
        self.intra_edges: list[tuple[int, int]] = []
        self.cross_edges: list[tuple[int, int]] = []
        self.all_edges: list[tuple[int, int]] = []
        self.schema_intra_edges: dict[int, list[tuple[int, int]]] = {
            s: [] for s in range(n_schemas)
        }
        self.transfer_probes: list[TransferProbe] = []

        self._build_items(rng)
        self._build_edges(rng)
        self._build_transfer_probes(rng)

    def _build_items(self, rng: random.Random) -> None:
        for item_id in range(self.n_items):
            # Evenly distribute items across schemas
            schema_id = (item_id * self.n_schemas) // self.n_items
            # Mildly varied difficulty across items (beta-like via triangular)
            difficulty = rng.triangular(0.25, 0.85, 0.52)
            novelty_affinity = rng.uniform(0.85, 1.15)
            spec = ItemSpec(
                item_id=item_id,
                schema_id=schema_id,
                intrinsic_difficulty=difficulty,
                novelty_affinity=novelty_affinity,
            )
            self.items.append(spec)
            self.schema_to_items[schema_id].append(item_id)

    def _build_edges(self, rng: random.Random) -> None:
        adj_sets: dict[int, set[int]] = {i: set() for i in range(self.n_items)}
        intra_set: set[tuple[int, int]] = set()
        cross_set: set[tuple[int, int]] = set()

        def add_edge(u: int, v: int, is_cross: bool) -> None:
            if u == v:
                return
            edge = canonical_edge(u, v)
            if edge in intra_set or edge in cross_set:
                return
            adj_sets[u].add(v)
            adj_sets[v].add(u)
            if is_cross:
                cross_set.add(edge)
            else:
                intra_set.add(edge)
                s_id = self.items[u].schema_id
                self.schema_intra_edges[s_id].append(edge)

        if self.flat_arbitrary:
            # Minimal/flat arbitrary fact regime: no schema rings, no relational clusters,
            # only sparse isolated pairings (~0.25 edges/item) with no structural hierarchy.
            n_sparse = max(1, self.n_items // 4)
            attempts = 0
            while len(cross_set) < n_sparse and attempts < n_sparse * 8:
                u = rng.randrange(self.n_items)
                v = rng.randrange(self.n_items)
                if u != v:
                    add_edge(u, v, is_cross=True)
                attempts += 1
            self.intra_edges = []
            self.cross_edges = sorted(cross_set)
            self.all_edges = sorted(cross_set)
            for i in range(self.n_items):
                self.adjacency[i] = sorted(adj_sets[i])
            return

        # 1. Intra-schema edges: connected ring + random chords for ~3 neighbors/item
        for s_id in range(self.n_schemas):
            members = self.schema_to_items[s_id]
            k = len(members)
            if k <= 1:
                continue
            # Ring backbone ensures every cluster is connected
            for idx in range(k):
                u = members[idx]
                v = members[(idx + 1) % k]
                add_edge(u, v, is_cross=False)
            # Add chords so each member has ~3 intra-schema neighbors (when k >= 4)
            if k >= 4:
                for u in members:
                    candidates = [m for m in members if m != u and m not in adj_sets[u]]
                    if candidates:
                        v = rng.choice(candidates)
                        add_edge(u, v, is_cross=False)

        # 2. Cross-schema bridge edges: connect adjacent schemas + random long-range bridges
        if self.n_schemas >= 2:
            for s_id in range(self.n_schemas):
                next_s = (s_id + 1) % self.n_schemas
                m1 = self.schema_to_items[s_id]
                m2 = self.schema_to_items[next_s]
                if not m1 or not m2:
                    continue
                # 2 bridge edges between adjacent schemas
                for _ in range(min(2, len(m1), len(m2))):
                    u = rng.choice(m1)
                    v = rng.choice(m2)
                    add_edge(u, v, is_cross=True)

            # Additional random cross-schema analogical bridges (~1 per schema)
            if self.n_schemas >= 3:
                for s_id in range(self.n_schemas):
                    other_schemas = [
                        o for o in range(self.n_schemas)
                        if o != s_id and o != (s_id + 1) % self.n_schemas
                        and o != (s_id - 1) % self.n_schemas
                    ]
                    if not other_schemas:
                        continue
                    target_s = rng.choice(other_schemas)
                    u = rng.choice(self.schema_to_items[s_id])
                    v = rng.choice(self.schema_to_items[target_s])
                    add_edge(u, v, is_cross=True)

        self.intra_edges = sorted(intra_set)
        self.cross_edges = sorted(cross_set)
        self.all_edges = sorted(intra_set | cross_set)
        for s_id in range(self.n_schemas):
            self.schema_intra_edges[s_id].sort()
        for i in range(self.n_items):
            self.adjacency[i] = sorted(adj_sets[i])

    def _build_transfer_probes(self, rng: random.Random) -> None:
        if self.n_transfer_probes == 0:
            return

        # Half within-schema compositional probes, half cross-schema bridge probes
        n_cross = self.n_transfer_probes // 2 if self.cross_edges else 0
        n_within = self.n_transfer_probes - n_cross

        probe_id = 0

        # Within-schema probes: pick a 2-hop path (a - b - c) inside a schema
        # where the probe tests the unstudied compositional link (a, c) via b.
        for idx in range(n_within):
            s_id = idx % self.n_schemas
            members = self.schema_to_items[s_id]
            s_edges = self.schema_intra_edges[s_id]
            if len(members) >= 3 and len(s_edges) >= 2:
                # Try to find a 2-hop path (u - mid - w) in the schema
                mid = rng.choice(members)
                intra_nbrs = [
                    n for n in self.adjacency[mid]
                    if self.items[n].schema_id == s_id
                ]
                if len(intra_nbrs) >= 2:
                    u, w = rng.sample(intra_nbrs, 2)
                    sources = tuple(sorted((u, mid, w)))
                    req_edges = tuple(sorted((canonical_edge(u, mid), canonical_edge(mid, w))))
                else:
                    e = rng.choice(s_edges)
                    sources = e
                    req_edges = (e,)
            elif s_edges:
                e = rng.choice(s_edges)
                sources = e
                req_edges = (e,)
            else:
                u = members[0]
                sources = (u,)
                req_edges = ()

            self.transfer_probes.append(
                TransferProbe(
                    probe_id=probe_id,
                    probe_type="within_schema",
                    source_items=sources,
                    schema_ids=(s_id,),
                    required_edges=req_edges,
                    difficulty=rng.uniform(0.38, 0.68),
                )
            )
            probe_id += 1

        # Cross-schema probes: anchored on a cross-schema bridge edge (u, v) plus
        # an optional neighbor w in one of the two schemas.
        for idx in range(n_cross):
            bridge = self.cross_edges[idx % len(self.cross_edges)]
            u, v = bridge
            su = self.items[u].schema_id
            sv = self.items[v].schema_id
            # Optionally extend by one intra-schema neighbor of u or v
            u_intra = [n for n in self.adjacency[u] if self.items[n].schema_id == su]
            if u_intra:
                w = rng.choice(u_intra)
                sources = tuple(sorted((u, v, w)))
                req_edges = tuple(sorted((bridge, canonical_edge(u, w))))
            else:
                sources = bridge
                req_edges = (bridge,)

            self.transfer_probes.append(
                TransferProbe(
                    probe_id=probe_id,
                    probe_type="cross_schema",
                    source_items=sources,
                    schema_ids=tuple(sorted((su, sv))),
                    required_edges=req_edges,
                    difficulty=rng.uniform(0.45, 0.75),
                )
            )
            probe_id += 1

    def get_public_graph(self) -> dict[int, list[int]]:
        """Return a defensive copy of the public adjacency list."""
        return {k: list(v) for k, v in self.adjacency.items()}

    def build_noisy_public_graph(
        self, rng: random.Random, noise_rate: float = 0.15
    ) -> dict[int, list[int]]:
        """Return a noisy undirected adjacency list with ~noise_rate edge dropout and spurious edges."""
        adj_sets: dict[int, set[int]] = {i: set() for i in range(self.n_items)}
        kept_edges: set[tuple[int, int]] = set()
        for edge in self.all_edges:
            if rng.random() >= noise_rate:
                kept_edges.add(edge)
                u, v = edge
                adj_sets[u].add(v)
                adj_sets[v].add(u)

        # Inject ~noise_rate spurious edges (non-existing in true graph)
        true_set = set(self.all_edges)
        n_spurious = max(1, int(round(len(self.all_edges) * noise_rate)))
        added = 0
        attempts = 0
        max_attempts = max(50, n_spurious * 20)
        while added < n_spurious and attempts < max_attempts:
            u = rng.randrange(self.n_items)
            v = rng.randrange(self.n_items)
            if u != v:
                e = canonical_edge(u, v)
                if e not in true_set and e not in kept_edges:
                    kept_edges.add(e)
                    adj_sets[u].add(v)
                    adj_sets[v].add(u)
                    added += 1
            attempts += 1

        return {i: sorted(adj_sets[i]) for i in range(self.n_items)}

    def get_item_schema(self, item_id: int) -> int:
        return self.items[item_id].schema_id

    def are_neighbors(self, u: int, v: int) -> bool:
        return v in self.adjacency[u]

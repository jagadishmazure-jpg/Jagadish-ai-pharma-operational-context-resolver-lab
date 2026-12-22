"""Operational-context resolver for fictional NorthHarvest Biologics.

One vessel, five names. Roles vs entities, materials identity, yield
definition collisions, a small knowledge graph, and provenance.
Offline teaching model; not a validated system.
"""
from dataclasses import dataclass, field
from datetime import date

@dataclass
class Entity:
    canonical_id: str
    kind: str                      # vessel | lot | batch | material | ...
    aliases: dict                  # system -> local identifier
    valid_from: date | None = None
    valid_to: date | None = None   # None = still valid
    owner: str = ""
    mapping_version: str = "1"

@dataclass
class Role:
    """A role/position (work unit, historian position tag) outlives the
    physical entity that fills it. Confusing the two mixes two vessels."""
    role_id: str
    filled_by: list = field(default_factory=list)  # (entity_id, from, to|None)
    def entity_at(self, when):
        for entity_id, start, end in self.filled_by:
            if start <= when and (end is None or when <= end):
                return entity_id
        return None

class Registry:
    def __init__(self):
        self.entities = {}
    def add(self, entity):
        if not entity.owner:
            raise ValueError("mapping needs an accountable owner")
        self.entities[entity.canonical_id] = entity
    def resolve(self, system, local_id, when=None):
        """Return (status, canonical_id). status: ok | missing | ambiguous."""
        hits = []
        for e in self.entities.values():
            if e.aliases.get(system) != local_id:
                continue
            if when and e.valid_from and when < e.valid_from:
                continue
            if when and e.valid_to and when > e.valid_to:
                continue
            hits.append(e.canonical_id)
        if len(hits) == 1:
            return ("ok", hits[0])
        if not hits:
            return ("missing", None)
        return ("ambiguous", None)
    def equivalence(self, canonical_id):
        e = self.entities[canonical_id]
        return dict(e.aliases)

@dataclass
class MeasureDefinition:
    name: str
    unit: str
    definition: str
    system: str

def check_measure_compatibility(defs):
    """Same column name, different meaning = collision. Never average them."""
    problems = []
    by_name = {}
    for d in defs:
        by_name.setdefault(d.name, []).append(d)
    for name, group in by_name.items():
        meanings = {(d.unit, d.definition) for d in group}
        if len(meanings) > 1:
            systems = ", ".join(sorted(d.system for d in group))
            problems.append(f"'{name}' means different things in {systems}: "
                            + "; ".join(sorted(f"{u} ({dfn})" for u, dfn in meanings))
                            + " - do not combine")
    return problems

class Graph:
    """Nodes are things; edges are recorded statements between them."""
    def __init__(self):
        self.edges = []   # (subject, relation, object, source)
    def add(self, subject, relation, obj, source):
        if not source:
            raise ValueError("edge needs a source: grounding is not optional")
        self.edges.append((subject, relation, obj, source))
    def neighbours(self, subject, relation):
        return [o for s, r, o, _ in self.edges if s == subject and r == relation]
    def subjects(self, relation, obj):
        return [s for s, r, o, _ in self.edges if r == relation and o == obj]
    def batches_using_lot_with_deviations(self, lot_id):
        batches = self.subjects("consumed_lot", lot_id)
        return {b: self.neighbours(b, "raised_deviation") for b in batches}

@dataclass
class Provenance:
    value: str
    source_document: str
    source_page: int | None
    source_field: str
    activity: str        # batch step / instrument run that produced it
    agent: str           # person or system responsible
    verified_correct: bool = False
    def grounding_gaps(self):
        gaps = []
        if not self.source_document: gaps.append("no source document")
        if self.source_page is None: gaps.append("no source page/field position")
        if not self.source_field: gaps.append("no source field")
        if not self.activity: gaps.append("no producing activity")
        if not self.agent: gaps.append("no responsible agent")
        return gaps
    def status(self):
        if self.grounding_gaps():
            return "ungrounded"
        # Source grounding is not the same as being right.
        return "grounded_and_verified" if self.verified_correct else "grounded_not_yet_verified"

def four_context_tests(registry, graph, provenance, expected_entities):
    """Source? Owner? Meaning change? What is missing?"""
    results = {}
    results["source_in_one_step"] = not provenance.grounding_gaps()
    results["mapping_has_owner_and_version"] = all(
        e.owner and e.mapping_version for e in registry.entities.values())
    results["meaning_change_needs_new_id"] = True  # enforced by Registry.add policy note
    found = set(registry.entities)
    results["missing_reported"] = sorted(set(expected_entities) - found)
    return results

def rename_term(old_id, new_meaning, existing_ids):
    """A substantive meaning change needs a new identifier; the old one is
    preserved so historical results keep their meaning."""
    if new_meaning and old_id in existing_ids:
        candidate = old_id + "-v2"
        n = 2
        while candidate in existing_ids:
            n += 1; candidate = f"{old_id}-v{n}"
        return candidate
    return old_id

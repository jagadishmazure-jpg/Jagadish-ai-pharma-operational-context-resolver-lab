from datetime import date
import pytest
from operational_context_resolver.core import *

def _reg():
    reg = Registry()
    reg.add(Entity("V1", "vessel",
        {"historian": "BR003", "maintenance": "BIO-2291", "validation_plan": "BRX-3"},
        valid_from=date(2024,1,1), valid_to=date(2026,6,30), owner="eng",
        mapping_version="3"))
    reg.add(Entity("V2", "vessel",
        {"historian": "BR003", "maintenance": "BIO-2847", "validation_plan": "BRX-3"},
        valid_from=date(2026,7,1), owner="eng", mapping_version="4"))
    return reg

def test_five_names_one_entity():
    assert _reg().equivalence("V1")["maintenance"] == "BIO-2291"
def test_resolve_by_system_and_date():
    assert _reg().resolve("maintenance", "BIO-2291", date(2026,3,1)) == ("ok", "V1")
def test_replacement_vessel_resolves_after_date():
    assert _reg().resolve("historian", "BR003", date(2026,9,1)) == ("ok", "V2")
def test_old_vessel_before_replacement():
    assert _reg().resolve("historian", "BR003", date(2026,3,1)) == ("ok", "V1")
def test_undated_shared_tag_ambiguous():
    assert _reg().resolve("historian", "BR003")[0] == "ambiguous"
def test_unknown_missing():
    assert _reg().resolve("maintenance", "BIO-9999", date(2026,9,1)) == ("missing", None)
def test_retired_asset_not_resolved_after_retirement():
    assert _reg().resolve("maintenance", "BIO-2291", date(2026,9,1))[0] == "missing"
def test_ownerless_mapping_rejected():
    with pytest.raises(ValueError):
        Registry().add(Entity("V9", "vessel", {}, owner=""))

def test_role_outlives_entity():
    role = Role("WU-BR-03", [("V1", date(2024,1,1), date(2026,6,30)),
                             ("V2", date(2026,7,1), None)])
    assert role.entity_at(date(2026,3,1)) == "V1"
    assert role.entity_at(date(2026,9,1)) == "V2"
    assert role.entity_at(date(2020,1,1)) is None

def test_yield_collision():
    defs = [MeasureDefinition("yield","g/L","per litre","a"),
            MeasureDefinition("yield","%","of theoretical","b")]
    assert len(check_measure_compatibility(defs)) == 1
def test_same_meaning_no_collision():
    defs = [MeasureDefinition("yield","%","of theoretical","a"),
            MeasureDefinition("yield","%","of theoretical","b")]
    assert check_measure_compatibility(defs) == []
def test_different_names_no_collision():
    defs = [MeasureDefinition("yield_g_l","g/L","per litre","a"),
            MeasureDefinition("yield_pct","%","of theoretical","b")]
    assert check_measure_compatibility(defs) == []

def _graph():
    g = Graph()
    g.add("BR-1", "consumed_lot", "LOT-1", "BR-1 p.14")
    g.add("BR-2", "consumed_lot", "LOT-1", "BR-2 p.11")
    g.add("BR-2", "raised_deviation", "DEV-1", "DEV-1")
    return g
def test_graph_traversal():
    assert _graph().batches_using_lot_with_deviations("LOT-1") == {"BR-1": [], "BR-2": ["DEV-1"]}
def test_graph_edge_needs_source():
    with pytest.raises(ValueError): Graph().add("a", "r", "b", "")
def test_graph_neighbours():
    assert _graph().neighbours("BR-2", "raised_deviation") == ["DEV-1"]

def test_provenance_grounded_not_verified():
    p = Provenance("91", "BR-1", 30, "yield_pct", "harvest", "OP-1")
    assert p.status() == "grounded_not_yet_verified" and p.grounding_gaps() == []
def test_provenance_verified():
    p = Provenance("91", "BR-1", 30, "yield_pct", "harvest", "OP-1", True)
    assert p.status() == "grounded_and_verified"
def test_provenance_gaps_named():
    p = Provenance("91", "", None, "", "", "")
    assert p.status() == "ungrounded" and len(p.grounding_gaps()) == 5

def test_four_tests_reports_missing():
    reg = _reg(); g = _graph()
    p = Provenance("91", "BR-1", 30, "yield_pct", "harvest", "OP-1")
    r = four_context_tests(reg, g, p, ["V1", "V2", "LOT-1"])
    assert r["source_in_one_step"] and r["mapping_has_owner_and_version"]
    assert r["missing_reported"] == ["LOT-1"]
def test_rename_term_new_id():
    assert rename_term("yield", True, {"yield"}) == "yield-v2"
    assert rename_term("yield", True, {"yield", "yield-v2"}) == "yield-v3"
    assert rename_term("yield", False, {"yield"}) == "yield"

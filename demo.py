import os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from operational_context_resolver.core import *

reg = Registry()
reg.add(Entity("VESSEL-0003", "vessel",
    {"historian": "S2.A14.BR003", "maintenance": "BIO-2291",
     "batch_system": "WU-BR-03", "drawing_register": "V-2140",
     "validation_plan": "BRX-3"},
    valid_from=date(2024,1,1), valid_to=date(2026,6,30),
    owner="engineering-data", mapping_version="3"))
reg.add(Entity("VESSEL-0007", "vessel",
    {"historian": "S2.A14.BR003", "maintenance": "BIO-2847",
     "batch_system": "WU-BR-03", "drawing_register": "V-2140",
     "validation_plan": "BRX-3"},
    valid_from=date(2026,7,1), owner="engineering-data", mapping_version="4"))
print("NorthHarvest Biologics (fictional) - one vessel position, five names")
print("historian tag in 2026-03:", reg.resolve("historian", "S2.A14.BR003", date(2026,3,1)))
print("historian tag in 2026-09:", reg.resolve("historian", "S2.A14.BR003", date(2026,9,1)))
print("historian tag, no date (ambiguous):", reg.resolve("historian", "S2.A14.BR003"))
print("unknown asset:", reg.resolve("maintenance", "BIO-9999", date(2026,9,1)))

role = Role("WU-BR-03", [("VESSEL-0003", date(2024,1,1), date(2026,6,30)),
                         ("VESSEL-0007", date(2026,7,1), None)])
print("role WU-BR-03 filled by, 2026-03:", role.entity_at(date(2026,3,1)),
      "| 2026-09:", role.entity_at(date(2026,9,1)))

defs = [MeasureDefinition("yield", "g/L", "grams per litre of harvest", "historian_report"),
        MeasureDefinition("yield", "%", "percent of theoretical", "batch_summary")]
for p in check_measure_compatibility(defs): print("collision:", p)

g = Graph()
g.add("BR-0412", "consumed_lot", "LOT-2231-B", "batch record BR-0412 p.14")
g.add("BR-0413", "consumed_lot", "LOT-2231-B", "batch record BR-0413 p.11")
g.add("BR-0413", "raised_deviation", "DEV-118", "deviation record DEV-118")
g.add("BR-0412", "produced_on", "VESSEL-0007", "batch record BR-0412 p.2")
print("batches using LOT-2231-B, with deviations:",
      g.batches_using_lot_with_deviations("LOT-2231-B"))

prov = Provenance("91 %", "BR-0412", 30, "yield_pct", "harvest step 22",
                  "operator OP-1", verified_correct=False)
print("provenance status:", prov.status(), "| gaps:", prov.grounding_gaps())
print("four tests:", four_context_tests(reg, g, prov,
      ["VESSEL-0003", "VESSEL-0007", "LOT-2231-B"]))
print("renamed term id:", rename_term("yield", True, {"yield"}))

import os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from operational_context_resolver.core import *

checks = []
def check(name, cond):
    checks.append(cond); print(("PASS" if cond else "FAIL") + ": " + name)

reg = Registry()
reg.add(Entity("V1", "vessel", {"maintenance": "BIO-2291", "historian": "BR003"},
               valid_from=date(2024,1,1), valid_to=date(2026,6,30), owner="eng"))
reg.add(Entity("V2", "vessel", {"maintenance": "BIO-2847", "historian": "BR003"},
               valid_from=date(2026,7,1), owner="eng"))
check("position tag resolves by date to the right physical vessel",
      reg.resolve("historian", "BR003", date(2026,3,1)) == ("ok", "V1")
      and reg.resolve("historian", "BR003", date(2026,9,1)) == ("ok", "V2"))
check("undated position tag is ambiguous, not guessed (reject case)",
      reg.resolve("historian", "BR003")[0] == "ambiguous")
check("unknown identifier reported missing, not invented",
      reg.resolve("maintenance", "BIO-0000", date(2026,9,1))[0] == "missing")
try:
    reg.add(Entity("V3", "vessel", {}, owner="")); ownerless = False
except ValueError:
    ownerless = True
check("ownerless mapping rejected (bypass rejected)", ownerless)
check("yield definition collision detected",
      len(check_measure_compatibility([
          MeasureDefinition("yield", "g/L", "per litre", "a"),
          MeasureDefinition("yield", "%", "of theoretical", "b")])) == 1)
g = Graph()
try:
    g.add("BR-1", "consumed_lot", "LOT-1", ""); sourceless = False
except ValueError:
    sourceless = True
check("graph edge without source rejected (bypass rejected)", sourceless)
g.add("BR-1", "consumed_lot", "LOT-1", "record p.1")
check("graph traversal retrieves recorded join",
      g.batches_using_lot_with_deviations("LOT-1") == {"BR-1": []})
check("grounded is not the same as verified correct",
      Provenance("91", "BR-1", 3, "yield", "step", "op").status()
      == "grounded_not_yet_verified")
check("meaning change gets a new identifier",
      rename_term("yield", True, {"yield"}) == "yield-v2")
print("GATE:", "PASS" if all(checks) else "FAIL")
sys.exit(0 if all(checks) else 1)

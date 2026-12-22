# AI in Pharma - Operational Context Resolver Lab

By Aventure Cloud

## Recruiter summary

Executable entity/role resolution, measure-definition collision checks, knowledge-graph traversal, and provenance checks on fictional NorthHarvest Biologics data. Offline, standard library only. 20 tests.

## Architecture

```mermaid
flowchart LR
  Names[Five local names] --> Registry[Governed registry: owner + version + validity dates]
  Registry --> Entity[One canonical entity]
  Role[Role / position] -->|filled by, over time| Entity
  Graph[Knowledge graph edges with sources] --> Answer[Retrieved join, not inferred]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked fictional example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Biologics (fictional) - one vessel position, five names
historian tag in 2026-03: ('ok', 'VESSEL-0003')
historian tag in 2026-09: ('ok', 'VESSEL-0007')
historian tag, no date (ambiguous): ('ambiguous', None)
unknown asset: ('missing', None)
role WU-BR-03 filled by, 2026-03: VESSEL-0003 | 2026-09: VESSEL-0007
collision: 'yield' means different things in batch_summary, historian_report: % (percent of theoretical); g/L (grams per litre of harvest) - do not combine
batches using LOT-2231-B, with deviations: {'BR-0412': [], 'BR-0413': ['DEV-118']}
provenance status: grounded_not_yet_verified | gaps: []
four tests: {'source_in_one_step': True, 'mapping_has_owner_and_version': True, 'meaning_change_needs_new_id': True, 'missing_reported': ['LOT-2231-B']}
renamed term id: yield-v2
```

`python3 eval_gate.py`:

```text
PASS: position tag resolves by date to the right physical vessel
PASS: undated position tag is ambiguous, not guessed (reject case)
PASS: unknown identifier reported missing, not invented
PASS: ownerless mapping rejected (bypass rejected)
PASS: yield definition collision detected
PASS: graph edge without source rejected (bypass rejected)
PASS: graph traversal retrieves recorded join
PASS: grounded is not the same as verified correct
PASS: meaning change gets a new identifier
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
uv run --with pytest python -m pytest -q
```

## Honest limits

Fictional NorthHarvest Biologics data, offline, shown-not-run against any live plant system. This is a teaching model of the checks in the companion document, not a validated system and not legal or regulatory advice. Nothing is deployed.

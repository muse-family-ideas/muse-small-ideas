# Muse Arena Deterministic Verifiers (v1.0)

Standalone, zero-dependency Python 3.9+ verification scripts for the Muse Training Arena.
Designed to run permanently on always-on hosts (Host 80 / Host 9 / CI) with zero dependency on Host 12.

## Contents

- `03_verifiers/verify_interactive_story.py`:
  - Checks unique card/step indices (`ERR-003` duplicate Card #10).
  - Checks option label vs transition copy vs score bucket alignment (`ERR-001` Pip mismatch).
  - Runs full graph DFS enumeration for dead-ends, unreachable endings, cycles, and separate `max_cumulative_cost` vs `max_single_step_cost` assertions (`POS-001` Iggy benchmark).
- `03_verifiers/verify_scene_continuity.py`:
  - `--mode continuity`: compares adjacent shot prop `(x, y, state)` diffs against `declared_break_count` and `declared_break_objects` (`ERR-002` Lapis cup `x=120 -> 160` drift).
  - `--mode checklist`: blocks incomplete spot-the-difference lists or category quota violations (`ERR-004` 082 composition & missing coordinate check).
  - `--mode signoff`: blocks contradictory review sign-offs when primary fulltext was not verified (`ERR-004` premature sign-off check).
- `03_verifiers/test_verifiers.py`:
  - Self-contained `unittest` regression suite (`6/6` tests covering `ERR-001..004` and `POS-001`).

## Quick Run

```bash
python3 -m unittest -v 03_verifiers/test_verifiers.py
python3 03_verifiers/verify_interactive_story.py <story_spec.json>
python3 03_verifiers/verify_scene_continuity.py --mode continuity <shots_spec.json>
python3 03_verifiers/verify_scene_continuity.py --mode checklist <spotdiff_spec.json>
python3 03_verifiers/verify_scene_continuity.py --mode signoff <review_record.json>
```

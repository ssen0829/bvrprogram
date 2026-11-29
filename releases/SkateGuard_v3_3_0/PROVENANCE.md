# Source and changes

The core is copied from the supplied `wall_bt/wall_bt/wall_core` reference player.
It retains the upstream geometry, tree, formation, target assignment and phase planner.
No ownership or license change is implied by this copy; consult the organizer for redistribution terms.

`cooperate33_core/adaptive.py` adds configurable raw-missile threat assessment, defensive overrides
and an experimental aspect-dependent launch gate. `player.py` integrates those extensions,
resolves target indices each frame and always emits the four action fields.
The stock reference under `wall_bt` is not modified.

The entry uses a normal static local-package import; no dynamic code loading.

`cooperate33_core/enhanced.py` adds radar-reference recovery, missile-target support, opportunity targeting, initial coverage and follow-up launch gates.

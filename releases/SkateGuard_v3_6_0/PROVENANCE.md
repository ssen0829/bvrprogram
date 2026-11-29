# Source and changes

The core is copied from the supplied `wall_bt/wall_bt/wall_core` reference player.
It retains the upstream geometry, tree, formation, target assignment and phase planner.
No ownership or license change is implied by this copy; consult the organizer for redistribution terms.

`focus36_core/adaptive.py` adds configurable raw-missile threat assessment, defensive overrides
and an experimental aspect-dependent launch gate. `player.py` integrates those extensions,
resolves target indices each frame and always emits the four action fields.
The stock reference under `wall_bt` is not modified.

The entry uses a normal static local-package import; no dynamic code loading.

`focus36_core/enhanced.py` adds radar-reference recovery, missile-target support, opportunity targeting, initial coverage and follow-up launch gates.

CR7.8 / SkateGuard 3.4: first head-on shot at 66 km, conservative follow-up gates,
and narrow release of a mate-reserved target when both assigned ranges exceed
70 km and the shooter has over 10 km advantage. Pending requests and airborne
coverage keep reservations. The original CR7.7 defensive policy is retained.

CR7.10 / SkateGuard 3.6: focus.py replaces nominal lane reservation with
own-radar feasible-target priority, while retaining pending launch and own
missile support. Head-on first/follow-up limits: 62/54 km; crossing 46 km,
cold 30 km. At ranges <=45 km, the same-shooter/target interval is 15 s;
beyond that range it remains 45 s. Launch settlement remains 6 s and
team-wide airborne count remains capped at two per target. No forced
last-round 40 km gate. Original full-defense thresholds are retained;
earlier-escape and staged-defense experiments were rejected.

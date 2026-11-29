# Source and changes

The core is copied from the supplied `wall_bt/wall_bt/wall_core` reference player.
It retains the upstream geometry, tree, formation, target assignment and phase planner.
No ownership or license change is implied by this copy; consult the organizer for redistribution terms.

`economy35_core/adaptive.py` adds configurable raw-missile threat assessment, defensive overrides
and an experimental aspect-dependent launch gate. `player.py` integrates those extensions,
resolves target indices each frame and always emits the four action fields.
The stock reference under `wall_bt` is not modified.

The entry uses a normal static local-package import; no dynamic code loading.

`economy35_core/enhanced.py` adds radar-reference recovery, missile-target support, opportunity targeting, initial coverage and follow-up launch gates.

CR7.8 / SkateGuard 3.4: first head-on shot at 66 km, conservative follow-up gates,
and narrow release of a mate-reserved target when both assigned ranges exceed
70 km and the shooter has over 10 km advantage. Pending requests and airborne
coverage keep reservations. The original CR7.7 defensive policy is retained.

CR7.9 / SkateGuard 3.5: derived from frozen CR7.8. economy.py constrains follow-up
head-on shots to 48 km, crossing shots to 44 km and cold shots to 28 km.
The final onboard missile requires <=40 km (or the stricter aspect limit).
First head-on shot remains 66 km. Team-wide airborne coverage cap is one per
target. Defense thresholds remain 60 km / 60 s and full escape, as in CR7.8.
The configurable staged-defense experiment is inactive in this selected policy.
No opponent source was recovered; late48 is only a local synthetic stress policy.

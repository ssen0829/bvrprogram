# SkateGuard 3.8 / CR8.3 candidate

Upload SkateGuard_v3_8_0.zip. Entry point player.py; Python standard library only.

Changes from CR8.2 / SkateGuard 3.7:
- Ship 2 uses outward OFFSET_APPROACH until simulation time 35 s when it has own radar and is not defending. Ship 1 keeps its original approach. This role follows the official scenario's higher-starting second ship.
- Pending launch requests reserve target coverage until confirmation or the existing 6 s settlement deadline, avoiding overcommit before missiles appear.
- An early defensive shot is permitted only on the same visible aircraft as the latched escape reference, within 46 km, outside a closing threat's 20 km / 20 s terminal gate. Nose, aspect, ammo and interval checks still apply; the escape maneuver remains EXTEND.

First/follow-up hot gates remain 58/48 km; crossing 46 km and cold 30 km.
Own-radar launch requirement, two-missile effective coverage cap, reset isolation,
launch backoff and delayed-request settlement remain enabled.

See reports/CR83_RELEASE_REVIEW.md and validation/cr83_comparison.json for measured
local results and regressions. Platform ELO of this release has not been measured.
This package contains no sessions, platform configuration, credentials or replays.

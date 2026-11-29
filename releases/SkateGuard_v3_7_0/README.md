# SkateGuard 3.7 / proposed CR8.2

Submit SkateGuard_v3_7_0.zip. Entry point: player.py. Standard library only.

Own-radar target selection prioritizes fewer airborne missiles before distance.
Head-on first/follow-up limits: 58/48 km. Crossing 46 km, cold 30 km.
Beyond 45 km retain 45 s interval; inside 45 km retain 15 s interval.
Pending launch settlement 6 s, max two airborne missiles per target, and
full incoming-missile defense remain enabled.

This is a locally tested candidate, not a guaranteed platform ranking gain.
See reports/CR82_RELEASE_REVIEW.md and validation/cr82_comparison.json.

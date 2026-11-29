# SkateGuard 3.11 / proposed CR8.6

Entry point: player.py. Standard library only.
Derived from SkateGuard 3.10.0. Two tactical changes:
- Bound fixed crank support to 18 seconds after a confirmed missile launch,
  then resume independent pressure / select a current radar firing opportunity.
  This does not assert that the missile is autonomous at 18 seconds.
- Shorten the second ship's initial outward offset from 35 seconds to 30 seconds
  on red / 32 seconds on blue, selected on the fixed local scenario.

Incoming missile defense thresholds (60 km / TTC 60 seconds), cached defensive
reference, own-radar launch legality, launch reservations, weapon limits and
contradicted-response revision remain inherited from 3.10.0.

See reports/CR86_RELEASE_REVIEW.md and validation/cr86_comparison.json for exact
local results, regressions, source snapshots and platform evidence limitations.
Local opponents include historical own versions and synthetic stress policies;
this is not evidence of beating the latest platform leaders. Platform ELO pending.
No credentials, browser sessions, external packages or network operations.

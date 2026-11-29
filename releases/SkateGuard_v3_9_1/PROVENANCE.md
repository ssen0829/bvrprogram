# Provenance

Derived from SkateGuard 3.8, itself based on the supplied Wall behavior tree.
Only the learned.py extension adds per-target response evidence and bounded
adaptation. No raw enemy fighter truth, opponent identity, hidden action
labels, external models, credentials, sessions or network calls are used.

Evidence motivating this hypothesis: incoming/cr83_iteration plus earlier
CR8.2 snapshots. The platform records have extensive duplicate trajectories.
Source-to-snapshot and ZIP equivalence are checked by scripts/audit_cr84.py.

The broader <=60 degree classifier was rejected after a holdout regression. The release requires an initially <=15 degree head-on aspect, with a regression distinguishing an oblique initial target aspect from a head-on evasion response.

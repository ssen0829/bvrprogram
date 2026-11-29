# Provenance

Based on the supplied Wall behavior tree and SkateGuard 3.9.1 / CR8.4.
revision.py adds observable contradiction handling for learned per-target memory.
No enemy fighter truth or opponent identity is consumed. The tested revision85
source is byte-equivalent after package renaming to revision310_core.

Evidence: 124 CR8.4 replays (56 independent trajectories including self games),
API rows for same-opponent-ID/side comparison with CR8.1, and three additional
CR8.1 raw replays in incoming/cr84_review. Missing Player logs are documented.

# SkateGuard 3.12 / CR8.6 candidate

Entry point player.py. Standard library only.

Complementary roles based on actual historical policies:
- Aircraft 1 uses CR8.1 first/follow-up hot windows (62/54 km) and nearest
  eligible radar target, then airborne missile count.
- Aircraft 2 retains CR8.5 windows (58/48 km) and coverage-first target choice.
- Both retain CR8.4 launch reservations, observed response classification,
  CR8.5 contradiction handling and fixed support budget of 18 seconds.
- Incoming defense remains 60 km / TTC 60 s; terminal defensive launch blocks,
  current own-radar target legality, coverage and reset guards stay in force.

Aircraft role comes only from its own aircraft number. No opponent names,
platform identities, scores or future observations are used.

See reports/CR86_HYBRID_REVIEW.md and validation/hybrid_release_comparison.json
for actual results including adverse changes. Local historical sources and
synthetic stress policies do not prove performance against latest platform foes.

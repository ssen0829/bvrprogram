# SkateGuard 3.15.0 — CR8.1 / CR8.4 combination

Entrypoint: player.py / Player. Standard library only.

Based directly on published CR8.4 (3.9.1), preserving its 35-second
opening, 35-second missile support, launch reservations, defensive
shootback and per-episode response learning. Uses CR8.1's nearest eligible
target ordering and 62/54 km first/follow-up shot windows. A newly observed
enemy launch revokes a contradicted passive-response classification.

No CR8.6 launch-profile trigger or roles; no shortened 18-second support.
Own-radar launch legality, incoming missile defense and episode reset remain.

See reports/MERGE8184_RELEASE_REVIEW.md in the repository for actual local
results, all regressions, platform evidence and limitations. Candidate ELO
is unmeasured. Local proxy opponents do not reproduce leaderboard players.

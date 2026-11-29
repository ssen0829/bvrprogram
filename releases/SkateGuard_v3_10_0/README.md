# SkateGuard 3.10 / CR8.5 candidate

Submission: SkateGuard_v3_10_0.zip. Entry point player.py. Standard library only.

Derived from CR8.4 / SkateGuard 3.9.1. Once a previously classified early-evasion
target is observed launching a missile at our team, revoke that target's passive
response classification and its evidence. Cancel only withdrawals associated
with that contradicted classification. The independent incoming-missile defense
remains active and retains priority. Other targets and normal missile support
retain their existing behavior.

First/follow-up hot limits remain 58/48 km, close follow-up interval 15 s,
far interval 45 s. Pending launch coverage, own-radar legality, settlement,
reset isolation and the restricted online response classifier remain enabled.

The change corrects stale episode memory. Platform ranking improvement has not
been measured. See reports/CR85_RELEASE_REVIEW.md, reports/CR85_PLATFORM_REVIEW.md
and validation/cr85_comparison.json for actual evidence, tests and limitations.
No sessions, network configuration, credentials or replays are in this package.

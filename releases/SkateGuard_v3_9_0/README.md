REJECTED INTERNAL DRAFT: broader response classification caused a holdout regression. Do not submit; final candidate is SkateGuard_v3_9_1.zip.

# SkateGuard 3.9 / CR8.4 candidate

Submission: SkateGuard_v3_9_0.zip. Entry: player.py. Standard library only.

The agent now identifies a limited, observable response within each episode.
After a confirmed own launch from >40 km against a head-on target, it checks
fresh own-radar observations between 4 and 35 seconds. If the target turns to
aspect >=110 degrees and has not been observed firing a missile at our team,
it records an early-evasion response for that target.

Only a classified target gets the adapted policy: follow-ups require <=44 km;
long-range support of a cold target is released; a new close shot is followed
by a 35-second withdrawal. Other targets retain the 3.8 policy. Evidence,
classifications and withdrawals reset between episodes. This is online
response identification and a bounded rule adaptation, not neural training.

Own-radar legality, pending launch reservations, timing/backoff, incoming
missile defense, target reference and episode isolation checks remain enabled.
See reports/CR84_RELEASE_REVIEW.md and validation/cr84_comparison.json.
Platform ELO of this package has not been measured. Synthetic opponents are
stress examples, not verified clones or the source of platform leaders.

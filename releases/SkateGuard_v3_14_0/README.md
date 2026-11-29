# CR8.1 independent branch / SkateGuard 3.14.0

Unpublished candidate, based directly on actual CR8.1 / SkateGuard 3.6.0. Entry point player.py, class Player. Standard library only.

Preserves CR8.1 nearest-eligible own-radar target priority, hot initial/follow-up windows of 62/54 km, 35-second radar support budget and original defensive behavior. No new opening offset, role split or defensive shootback branch.

Changes (normal 62/54 km envelope remains intact):
- Count pending launch reservations alongside confirmed airborne missiles to avoid exceeding the per-target coverage cap before telemetry confirms a shot.
- Reuse observable passive-evasion learning and contradiction revision from 3.11.0. Only confirmed own launches and fresh own radar can establish a response. A target observed firing loses its passive label. Episode reset clears all learned state.

This is an independent branch, not a rename of CR8.6 / 3.13.0. Current platform CR8.1 remains unchanged. Uploading under a separate name such as CR8.1-plus is suggested only if evaluating this candidate. Local results and adverse changes are recorded in reports/CR81_BRANCH_REVIEW.md in the repository. Platform ELO improvement is unmeasured.

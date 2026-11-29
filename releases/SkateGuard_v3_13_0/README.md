# SkateGuard 3.13.0 / proposed CR8.6

Unpublished candidate. Entry point: `player.py`, class `Player`; standard library only.

Baseline is actual CR8.5 / SkateGuard 3.11.0. Aircraft 1 may use a 62/54 km hot first/follow-up envelope and nearest legal target priority only after fresh observed opponent missile launches indicate a 40–58 km launch regime. Aircraft 2 retains 58/48 km and coverage priority. With no evidence, or any observed first launch outside that band, both retain baseline roles.

The launch profile uses only episode-local missile observations and the victim aircraft's own fresh radar track. A missile must be first observed at age 0–3 seconds, within 60 seconds of the first observed missile exchange. Late chase/retaliation shots cannot activate the opening role. The recorded distance is an observed approximation, not exact launch telemetry. No opponent name, Player ID, platform ranking or raw enemy aircraft position is consulted. Reset clears the profile. Existing radar legality, pending-shot settlement, actual-missile support, missile defense and close-threat launch restrictions remain in place.

This package does not contain the experimental initial-counterfire or delayed-escape branches. Local outcome comparisons and regressions are recorded in `reports/CR86_OBSERVED_RELEASE_REVIEW.md` in the repository. Local testing cannot establish platform ELO improvement or guarantee wins against v5 or other unavailable opponent sources.

Upload only the ZIP. Use platform display name CR8.6 if choosing to evaluate this candidate; no platform upload has been performed by the developer tools.

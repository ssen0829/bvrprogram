# Delayed response development candidate / 3.22.0

Parent: frozen 3.19 / CR8.1_REVENGE / Player245. Not 3.20 / CR8.8 /255.
3.21 experiments were rejected and never released.
Standard-library Player entry: player.py. No network or external model.

Keep first58km, cold30km, evasion44km and incoming-missile defense unchanged.
A fresh enemy missile (age0..3s) and current own-radar observation jointly
profile that shooter when the measured range is46..52km or60..70km.
Only after35s from that observation can a hot follow-up use54km instead48km.
35s reuses the inherited support interval; it does not identify the actual
enemy guidance behavior. Profiles are per-target and cleared on reset.
No name, Player ID or side-specific strategy lookup.

Local 42 paired conditions: {'win': 15, 'draw': 23, 'loss': 4, 'error': 0} -> {'win': 16, 'draw': 22, 'loss': 4, 'error': 0}.
2:0 wins: 6 -> 6.
Additional repeated-condition checks: {'win': 2, 'draw': 6, 'loss': 0, 'error': 0} -> {'win': 4, 'draw': 4, 'loss': 0, 'error': 0}.
All conditions plus repeats have 39 distinct trajectory pairs;
repeated trajectories are not independent strength evidence.
Uncontrolled seeds; synthetic opponents are not leaderboard source clones.
This is a small local improvement, not verified platform strength or ELO.
No guarantee of victory. Evidence: reports/COMMIT322_REVIEW.md in repository.

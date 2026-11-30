# CR8.1 REVENGE initiative candidate / 3.20.0

Parent: frozen SkateGuard3.19.0 / CR8.1_REVENGE (screenshot association).
Entry player.py; standard library only; no network access or external model.
Opponent tactics are inferred only from current-episode observable geometry.
An unfired team can open at62km only against an own-radar head-on target
(aspect<=15deg). Once an actual own missile confirms that opening geometry,
the unfired wingman can use the62km opening gate too. Otherwise the parent58km
first gate applies. Follow-up48km and cold30km gates, reservations, own-radar
requirements, incoming-missile defense and3.19 response memory are retained.
All learned state is cleared on reset. No opponent-name or red/blue special cases.

Local30-condition comparison: {'win': 13, 'draw': 16, 'loss': 1, 'error': 0} -> {'win': 16, 'draw': 14, 'loss': 0, 'error': 0}.
2:0 wins: 6 -> 6.
No controlled seeds; synthetic pressure opponents are not leaderboard clones.
Candidate platform ELO unmeasured. No guarantee of victory or2:0.
Evidence: reports/INITIATIVE320_REVIEW.md in the repository.

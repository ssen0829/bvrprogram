# CR8.4 REVENGE adaptive candidate / 3.19.0

Parent: frozen SkateGuard 3.18.0. Entry player.py; standard library only.
Opponent profiles use current-episode radar and observed missile information.
First confirmed shot geometry is stored per target. Initially head-on active
opponents retain the parent policy. Initially oblique (15-60deg) active opponents
can be classified after a confirmed shot and a fresh own-radar turn observation
(4-35s, aspect>=110deg). Such targets use the44km follow-up gate and no extra
fixed35s withdrawal. Parent passive-target withdrawal and missile defense remain.
Reset discards all opponent profile state. No opponent-name or side-specific rules.

Local28-condition comparison: {'win': 12, 'draw': 16, 'loss': 0, 'error': 0} -> {'win': 13, 'draw': 15, 'loss': 0, 'error': 0}.
2:0 wins: 7 -> 6.
Mission seeds uncontrolled. Synthetic opponents are not leaderboard clones.
No platform evaluation of this candidate. No guarantee of wins or2:0.
Report: reports/PROFILE319_REVIEW.md in the repository.

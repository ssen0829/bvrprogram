# CR8.1 复盘与 CR8.2 候选版

已下载 31 场原始回放；排除 2 场自对局，对外为 19 胜、4 负、6 平。
3.7 候选：首发/补射窗口 58/48 km，优先选择在空导弹较少的合法目标。
相同 8 场本地对照：修改前后均为 5 胜、3 平、0 负。对 3.2 两平变两胜，对 Grind 两胜变两平；对当前 3.6 的额外两场直面对战均平。因此不能宣称整体变强，建议作为候选评测；平台 ELO 尚未测得。
包：dist/CR8.2.zip；校验：validation/cr82_release_audit.json。

CR8.1 = SkateGuard 3.6.0, confirmed by the user. Snapshot: 31 records, 2 self games, 19 external wins / 4 losses / 6 draws. These are unfinished-evaluation snapshot counts.
31 replays passed metadata SHA256 and byte-size checks; 27 distinct normalized trajectories including self games.
Duplicate groups: [[7881, 7883], [7887, 7899, 7900], [7889, 7942]]

## Evidence and hypotheses

Confirmed shot timings and remaining ammunition below are ACMI observations. A last sample does not alone prove the cause of aircraft loss. Missing: Player runtime phase/weapon-gate logs and exact own-radar availability. Available backend logs are startup notices only; one logs endpoint returned 403.

- Match 7895, red: first missile appearances (line, frame seconds) [(788, 156.0), (1232, 215.0), (1975, 326.0), (1995, 329.0), (2766, 440.0), (3383, 548.0)]; last aircraft samples (line, frame, ammo) {'red_1': (4135, 721.0, '0.0'), 'red_2': (2606, 401.0, '2.0')}. Source: `incoming/cr81_review/match_7895/replay.acmi`.
- Match 7933, red: first missile appearances (line, frame seconds) [(788, 156.0), (1035, 197.0), (1162, 215.0), (1575, 272.0), (1620, 278.0), (2012, 334.0), (2125, 352.0)]; last aircraft samples (line, frame, ammo) {'red_1': (2736, 434.0, '1.0'), 'red_2': (3815, 690.0, '0.0')}. Source: `incoming/cr81_review/match_7933/replay.acmi`.
- Match 7941, red: first missile appearances (line, frame seconds) [(788, 156.0), (1035, 197.0), (1588, 275.0), (1865, 321.0), (2564, 426.0), (3125, 497.0), (3568, 568.0), (3616, 576.0)]; last aircraft samples (line, frame, ammo) {'red_1': (4157, 647.0, '0.0'), 'red_2': (4461, 721.0, '0.0')}. Source: `incoming/cr81_review/match_7941/replay.acmi`.
- Match 7943, blue: first missile appearances (line, frame seconds) [(790, 156.0), (1236, 215.0), (1977, 326.0), (1997, 329.0), (2783, 443.0), (3463, 567.0)]; last aircraft samples (line, frame, ammo) {'blue_1': (4139, 721.0, '0.0'), 'blue_2': (2620, 403.0, '2.0')}. Source: `incoming/cr81_review/match_7943/replay.acmi`.

Hypothesis: repeated roughly 51–52 km follow-ups and target concentration can waste missiles against evasive opponents. Not established as the cause of a particular platform defeat. Candidate changes: first/follow-up 58/48 km; among legal targets prioritize fewer airborne missiles before distance. Own-radar, pending-request and incoming-defense safeguards retained.

## Actual before/after results

| Opponent | 3.6 red / blue | 3.7 red / blue |
|---|---|---|
| releases/SkateGuard_v3_2_0/player.py | draw (1:1 red:blue) / draw (1:1 red:blue) | win (2:0 red:blue) / win (1:2 red:blue) |
| benchmarks/cr77_guardian/player.py | win (2:1 red:blue) / draw (2:2 red:blue) | draw (2:2 red:blue) / win (0:2 red:blue) |
| wall | win (2:0 red:blue) / win (0:2 red:blue) | win (2:0 red:blue) / win (0:2 red:blue) |
| grind | win (1:0 red:blue) / win (0:1 red:blue) | draw (0:0 red:blue) / draw (0:0 red:blue) |

Comparable eight games: before 5W/3D/0L; after 5W/3D/0L. The candidate improved against 3.2, regressed against Grind, and changed the winning side against Guardian. Separate direct versus 3.6: two draws. No measured overall win-rate increase or platform ELO gain.

The rejected 62/48 km and 60/48 km candidates each lost both games against 3.2. The 60/48 candidate also drew both Grind games. See immutable snapshots and matches.json in the experiment folders listed in validation/cr82_comparison.json.

## Reproduction

```powershell
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/review_cr81.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_cr82.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr82.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/report_cr82.py
```

The two new behavioral regressions fail on 3.6 and pass on the candidate. Audit also runs reset/action, maneuver-contract and terminal-condition checks, and verifies ZIP CRC, exact source bytes, extracted import and tested snapshot equivalence.

# hold48 最新重复交锋核对

统计窗口：UTC 2026-11-29 14:39 以后（北京时间 22:39 以后）。

| 对阵 | 记录数 | 胜负平 | 独立轨迹 |
|---|---:|---|---:|
| CR8.1 vs v6-hold48-veto | 5 | {'loss': 5} | 2 |
| CR8.1 vs v7-hold48-nopressure | 10 | {'win': 10} | 2 |
| CR8.4 vs v6-hold48-veto | 4 | {'win': 2, 'loss': 2} | 2 |
| CR8.4 vs v7-hold48-nopressure | 2 | {'loss': 1, 'draw': 1} | 2 |

## 重复组

- CR8.1 / v7-hold48-nopressure / red：[11332, 11330, 11328, 11320, 11337]。
- CR8.1 / v7-hold48-nopressure / blue：[11331, 11329, 11325, 11341, 11333]。
- CR8.4 / v7-hold48-nopressure / blue：[11310]。
- CR8.4 / v7-hold48-nopressure / red：[11303]。
- CR8.4 / v6-hold48-veto / red：[11290, 11384]。
- CR8.4 / v6-hold48-veto / blue：[11387, 11359]。
- CR8.1 / v6-hold48-veto / blue：[11379, 11367, 11350]。
- CR8.1 / v6-hold48-veto / red：[11371, 11363]。

## 结论边界

重复轨迹仍会逐场影响平台 ELO，但不能视为同等数量的独立战术样本。
红蓝两侧结果需分别看；特定对手克制不能推广为对全部对手失效。
API seed 不同仍可能得到相同轨迹；以解析后轨迹为重复判断。
完整对局 ID、双方身份、阵营、比分、逐弹发射与回放路径见 validation/hold48_latest_evidence.json。

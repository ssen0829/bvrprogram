# CR8.7 两项修正假设的实际检查

线上结果见 CR87_PLATFORM_REVIEW.md。本轮下载、分析后只检验两项假设，没有发布新 ZIP。

| 分支 | 胜 | 平 | 负 | 错误 | 相对原版胜平负变化 |
|---|---:|---:|---:|---:|---|
| 原版 CR8.7 | 2 | 6 | 0 | 0 | 基线 |
| reserve_final_two_45km | 1 | 6 | 1 | 0 | {'unchanged': 6, 'regressed': 2} |
| bounded_support_before_escape | 2 | 6 | 0 | 0 | {'unchanged': 8} |

## 结论

末两发限制 45 km 的分支出现新败局，淘汰。不能由“线上早期无弹”直接推导为“一律缩短发射距离就更强”。
远距来弹下短暂保持本机导弹支持的分支，没有胜平负提升，暂不发布。它会改变防御时序，接口测试通过不意味着战术风险已被排除。
支持分支实际有 24 条决策记录触发，不是未执行的空测试；源文件行号保存在比较 JSON。
局部同胜平负仍可能隐藏存活飞机数变化，本报告保留所有比分。新代理仅用于压力测试，不是线上 v7-hold48-nopressure 的等价复刻。
测试只覆盖 4 个对手红蓝各一场：延迟发射/长支持代理、实际 8.1、实际 8.4、Guardian。场景及对手指纹可比，随机种子未控制，不能当作平台强度证明。
两套单元检查共 101 次执行通过，包含重复继承用例；原版对末两发新断言按预期失败，只证明策略实现不同，不证明旧版是工程错误。
下一步有效证据应是可稳定复现线上败局的场景与观测，或同对手版本/阵营的新增平台结果。当前仍缺线上逐帧 Player 决策日志；不应继续用旧代理总胜率为新版本背书。

## 逐条件对照

| 分支 | 对手 | 阵营 | 原版 | 分支 | 变化 |
|---|---|---|---|---|---|
| reserve_final_two_45km | experiments/cr87review/hold48proxy87/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| reserve_final_two_45km | experiments/cr87review/hold48proxy87/player.py | blue | draw 1:1 | loss 1:0 | regressed |
| reserve_final_two_45km | releases/SkateGuard_v3_6_0/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| reserve_final_two_45km | releases/SkateGuard_v3_6_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged |
| reserve_final_two_45km | releases/SkateGuard_v3_9_1/player.py | red | win 2:1 | draw 1:1 | regressed |
| reserve_final_two_45km | releases/SkateGuard_v3_9_1/player.py | blue | draw 1:1 | draw 2:2 | unchanged |
| reserve_final_two_45km | benchmarks/cr77_guardian/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| reserve_final_two_45km | benchmarks/cr77_guardian/player.py | blue | win 1:2 | win 1:2 | unchanged |
| bounded_support_before_escape | experiments/cr87review/hold48proxy87/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| bounded_support_before_escape | experiments/cr87review/hold48proxy87/player.py | blue | draw 1:1 | draw 1:1 | unchanged |
| bounded_support_before_escape | releases/SkateGuard_v3_6_0/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| bounded_support_before_escape | releases/SkateGuard_v3_6_0/player.py | blue | draw 2:2 | draw 1:1 | unchanged |
| bounded_support_before_escape | releases/SkateGuard_v3_9_1/player.py | red | win 2:1 | win 2:1 | unchanged |
| bounded_support_before_escape | releases/SkateGuard_v3_9_1/player.py | blue | draw 1:1 | draw 1:1 | unchanged |
| bounded_support_before_escape | benchmarks/cr77_guardian/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| bounded_support_before_escape | benchmarks/cr77_guardian/player.py | blue | win 1:2 | win 1:2 | unchanged |

上表比分保留平台原始红:蓝顺序；胜平负按被测试 Agent 阵营计算。完整目录、对手指纹与 result.json 引用见 validation/cr87_iteration_comparison.json。

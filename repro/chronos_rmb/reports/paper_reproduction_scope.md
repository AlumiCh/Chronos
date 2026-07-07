# Chronos RMBench 基准复现目标范围

检查日期：2026-07-07

## 来源

本文件只登记 RMBench 基准复现目标和当前公开资源边界，不登记实验完成状态。阶段完成状态仍以 `phase_plan.md` 为准。

| 来源 | 角色 | 备注 |
|---|---|---|
| `README.md` | official repo reference | 当前仓库公开范围和 RMBench 训练/评估入口 |
| `RMBench/README.md` | benchmark reference | RMBench 数据、assets、policy 使用入口 |
| `https://arxiv.org/abs/2606.30318` | paper source | Chronos 论文摘要、总体指标和公开版本 |
| `https://arxiv.org/html/2606.30318` | paper source | 论文实验章节和表格目标 |
| `https://arxiv.org/abs/2603.01229` | benchmark source | RMBench 论文与 benchmark 任务范围 |

## RMBench 基准目标

本次复现只聚焦 RMBench 基准。RMBench 基准目标至少应覆盖：

| 论文对象 | 内容 | 复现含义 |
|---|---|---|
| Table V | RMBench memory-dependent tasks | 7 个 RMBench 任务、50 demos / 100 eval trials，复现 Chronos 平均 `73.6%` 和各任务成功率 |
| Figure 7 | RMBench qualitative rollouts | 生成或索引 7 个 RMBench 任务的 rollout 视频/关键帧证据 |
| Figure 8 | RMBench representation visualization | 对代表性 RMBench 任务生成 state token / historical context 的可视化或记录接口缺口 |
| RMBench baseline table | DP、ACT、pi0.5、X-VLA、Mem-0、Chronos | 区分本地复现结果与 reported-only baseline，不把 reported-only 当成本地复现 |

## 当前公开资源边界

- 当前仓库 README 明确当前 release 聚焦 RMBench implementation。
- 当前可直接推进的主线是 RMBench full-task data/training/eval/table reproduction。
- 其他实验范围不纳入本次 phase plan；若后续需要，应由用户另行发起新的目标和边界。

## 当前本地证据基线

- Phase 2 已完成 `cover_blocks demo_clean` 本地重采集 55 条、`50 train / 5 test` split、pointcloud `[L, 1024, 6]` 和 scaler。
- Phase 3 已完成 `cover_blocks` 1 epoch / 小 batch 训练 smoke，并验证 `last.ckpt` 可加载。
- Phase 4 eval smoke 尚未完成；RMBench 基准复现计划应在 Phase 4 之后继续推进，而不是直接进入最终汇报。

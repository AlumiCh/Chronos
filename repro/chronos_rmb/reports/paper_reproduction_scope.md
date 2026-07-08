# Chronos RMBench 基准复现目标与资源审计

检查日期：2026-07-08

## 定位

本文件对应 `phase_plan.md` 的 `P5-T1` 和 `P5-T2`：把 RMBench 论文级复现目标拆成明确的表格、图示、指标、任务和资源差距。本文只登记目标范围和资源门禁，不登记实验完成状态；阶段完成状态仍以 `phase_plan.md` 为准。

## 来源

| 来源 | 角色 | 本文使用方式 |
|---|---|---|
| `CURRENT_DECISIONS.md` | local source of truth | 当前主线、只读/可写边界、P0-P4 本地证据基线 |
| `phase_plan.md` | local source of truth | Phase 5 任务定义和完成状态 |
| `REPO_MAP.md` | local navigation | 文档登记和可编辑范围 |
| `README.md` | upstream reference | 当前 release 范围、训练/eval 入口、55 demos 示例 |
| `RMBench/README.md` | upstream reference | RMBench 数据、assets、policy 和 baseline 入口 |
| `RMBench/data/_download.py` | upstream reference | 官方数据下载 pattern：`data/*/demo_clean/**` |
| `RMBench/task_config/demo_clean.yml` | upstream reference | `demo_clean` 配置：55 episodes、pointcloud 1024 |
| `RMBench/policy/Chronos/eval.sh` | upstream reference | 官方 eval 参数：task、task_config、ckpt、seed、gpu |
| `https://arxiv.org/html/2606.30318` | paper source | Chronos Table V、Figure 7、Figure 8、指标和 result-source 说明 |
| `https://arxiv.org/html/2603.01229` | benchmark source | RMBench 任务描述和 Mem-0/RMBench 资源背景 |

## 链路检查

| 项 | 检查结果 |
|---|---|
| 输入 | 本地 P0-P4 已有 `cover_blocks demo_clean` 数据、scaler、短训练 checkpoint、1 episode eval smoke；其余 Table V 任务数据未在本阶段逐项做 HDF5/pointcloud 审计 |
| 处理流程 | Phase 5 只做目标抽取、资源差距分类和执行门禁；不启动长训练、100-trial eval、baseline 训练或真实机器人采集 |
| 状态变化 | 本文形成后，Phase 5 可进入完成状态；2026-07-08 路线更新为 Phase 6 先做 `cover_blocks` 单任务论文级复现，Phase 7-8 再做剩余任务数据下载和复现 |
| 输出 | 本文覆盖 `P5-T1` 和 `P5-T2`；`repro/chronos_rmb/reports/rmbench_execution_plan.md` 覆盖 `P5-T3` |
| 上下游影响 | Phase 6 使用本文目标表先复现 `cover_blocks`；Phase 7-8 再处理剩余 6 个任务的数据下载、split/scaler、训练/eval；Phase 9/10 再做 baseline、表格重建、声明和汇报 |

## RMBench Table V 目标矩阵

Chronos 论文 Table V 的 RMBench 设置为 7 个 memory-dependent tasks、每任务 50 demonstrations、100 evaluation trials。所有数值为 success rate。Average 是 7 个任务的 unweighted macro-average。

| Task | DP (96.8M) | ACT (80.0M) | pi0.5 | X-VLA (0.9B) | Mem-0 | Chronos (0.3B) | 本地复现目标 |
|---|---:|---:|---:|---:|---:|---:|---|
| Rearrange Blocks | 0% | 29% | 13% | 13% | 89% | 98% | Chronos 100-trial success rate；baseline 分 reported-only / reproduced |
| Put Back Block | 0% | 0% | 11% | 18% | 90% | 98% | 同上 |
| Swap Blocks | 11% | 2% | 24% | 16% | 67% | 99% | 同上 |
| Swap T | 20% | 2% | 15% | 3% | 14% | 93% | 同上 |
| Battery Try | 10% | 19% | 16% | 26% | 28% | 29% | 同上；需额外关注接触/插入失败，不只按 memory 归因 |
| Cover Blocks | 0% | 0% | 0% | 2% | 68% | 96% | 已有 smoke 闭环；仍需论文级训练和 100-trial eval |
| Press Button | 0% | 0% | 0% | 0% | 0% | 2% | 同上；需额外关注 digit/OCR 能力和计数状态 |
| Average | 5.8% | 7.4% | 11.2% | 11.1% | 50.8% | 73.6% | 7 任务 unweighted macro-average |

说明：arXiv HTML 对 pi0.5 和 Mem-0 的参数量列存在公式/文本脱落；本文保留方法名和数值目标，不把脱落的参数量补写成事实。baseline 参数量清单留给 Phase 8 `rmbench_baseline_scope.md` 逐项核对。

## 指标、trial 数和图示目标

| 对象 | 论文目标 | 本地记录要求 |
|---|---|---|
| per-task success rate | 成功 rollout 数 / eval rollout 总数；每任务 100 trials | 保存 eval 命令、seed、trial 数、`_result.txt`、terminal log、checkpoint 路径 |
| macro average | 7 个 RMBench tasks 的 per-task success rate 等权平均 | `rmbench_table_v.md` 中显式列出 7 项和平均值，不用 smoke 结果代替 |
| Figure 7 qualitative rollout | 七任务代表性时序帧或视频 | 只在有 per-task eval 输出后生成或索引 |
| Figure 8 representation | Swap Blocks 与 Put Back Blocks 的 state token / historical context PCA 轨迹 | 需要额外 feature dump wrapper；当前公开代码是否直接暴露接口未验证 |

## RMBench 任务资源差距矩阵

| Task | 论文目标 | 当前本地可执行状态 | 数据 / scaler 状态 | 分类 | 下一步 |
|---|---|---|---|---|---|
| Rearrange Blocks | Chronos 98%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；可能需下载或重采集 | P7-T1/P7-T2 |
| Put Back Block | Chronos 98%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；可能需下载或重采集 | P7-T1/P7-T2 |
| Swap Blocks | Chronos 99%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；可能需下载或重采集 | P7-T1/P7-T2 |
| Swap T | Chronos 93%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；可能需下载或重采集 | P7-T1/P7-T2 |
| Battery Try | Chronos 29%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；物理接触失败风险高 | P7-T1/P7-T2 |
| Cover Blocks | Chronos 96%，100 trials | 已完成数据、scaler、1 epoch 短训练和 1 episode eval smoke | 本地 55 条重采集、50/5 split、pointcloud `[L, 1024, 6]`、scaler 已验证 | 当前优先推进到单任务论文级训练/eval；长训练和 100-trial eval 仍需授权 | P6-T1/P6-T4 |
| Press Button | Chronos 2%，100 trials | 未做本地 train/eval smoke | 未审计 HDF5、pointcloud、split、scaler | 后置到剩余任务阶段；可能需 digit/OCR 能力诊断 | P7-T1/P7-T2 |

## 资源类型分类

| 项 | 当前分类 | 判断依据 | 后续条件 |
|---|---|---|---|
| Chronos `cover_blocks` smoke | 当前可执行 | P2-P4 本地报告已有数据、scaler、checkpoint 和 1 episode eval 证据 | 不能上升为论文级数值；Phase 6 先做长训练和 100 trials |
| Chronos 其余 6 个 RMBench tasks | 后置到剩余任务阶段 | 论文目标已明确，但本阶段未验证本地数据、split、pointcloud、scaler | `cover_blocks` 完成或明确阻断后，在 Phase 7-8 下载数据并复现 |
| 公开 HDF5 数据 | 需下载/审计或重采集 | 官方下载 pattern 覆盖 `data/*/demo_clean/**`，但本地只验证过 `cover_blocks` 重采集数据 | P7-T1 给出剩余任务 episode 数、pointcloud shape 和 schema |
| scaler | 需逐任务生成/验证 | 当前只有 `cover_blocks` scaler 经过训练路径验证 | `cover_blocks` 继续使用当前 scaler；剩余任务在 P7-T3 逐任务生成/验证 |
| DP / ACT | 需外部 baseline 或 reported-only | RMBench README 指向外部 policy 文档；本阶段不复现 baseline | Phase 9 决定本地复现或 reported-only |
| pi0.5 / X-VLA / Mem-0 | 需外部 baseline / reported-only | Table V 说明 baseline 多数为 officially reported results；当前仓库未提供完整复现闭环证据 | Phase 9 核对代码、checkpoint、参数量和可复现性 |
| Figure 7 rollout | blocked by Phase 8 | 需要每任务训练/eval 输出 | Phase 8 后生成或索引 |
| Figure 8 representation | blocked by feature dump | 需要中间 state token / historical context，可视化 wrapper 未实现 | 有 `cover_blocks`/剩余任务 checkpoint 后再设计最小 overlay hook |

## 明确未验证 / 假设

- 未验证除 `cover_blocks` 外 6 个 Table V 任务的本地 HDF5 是否存在、是否为 55 条、是否有非空 `[L, N, 6]` pointcloud。
- 未验证官方公开下载数据是否已经包含 Table V 全部 7 个任务的可训练 pointcloud 数据。
- 未验证 Chronos 公开 release 是否包含论文级完整训练超参、预训练 checkpoint 或 Figure 8 直接可用的特征导出接口。
- 未验证 baseline 代码、checkpoint、模型参数量和运行成本；Phase 8 前所有 baseline 结果都按 reported-only 处理。
- 本文不修改官方代码，不启动长训练，不运行完整 benchmark。

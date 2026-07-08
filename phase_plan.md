# Chronos 复现阶段计划

本文档是当前仓库的复现任务状态来源。阶段代表一个可验收的小目标；阶段内任务代表完成该目标所需的可执行小步骤。一个较大的工作如果本身就是独立小目标，可以单独成为一个阶段，但该阶段内仍应拆成多个任务。阶段数量不固定，后续可按实际复现进展增删。

执行顺序为 Phase 0 -> Phase 10；展示顺序按阶段号从大到小排列，便于优先查看最终交付目标。

## Phase 10：RMBench 基准复现记录和汇报交付

目标：在完成或明确阻断 RMBench 基准复现后，整理可交接、可汇报、可追溯的最终材料。该阶段不再替代 Phase 4 eval smoke；它必须位于 RMBench 基准复现链路之后。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P10-T1 | 汇总 RMBench 基准复现实验流水账和证据索引 | P9-T4 | `repro/chronos_rmb/reports/repro_record.md` | 有 RMBench 目标矩阵、commit、环境、数据、命令、训练、checkpoint、eval、baseline、阻断原因和证据路径 | |
| P10-T2 | 整理学长/汇报版本 | P10-T1 | `repro/chronos_rmb/reports/supervisor_report.md` | 能说明 RMBench 已跑通内容、未跑通原因、风险和下一步 | |
| P10-T3 | 回填最终阶段状态和有效决策 | P10-T2 | `phase_plan.md`、`CURRENT_DECISIONS.md`、`REPO_MAP.md` | 阶段状态、当前决策、仓库地图与实际证据一致 | |

## Phase 9：RMBench 表格重建、baseline、误差分析和复现声明门禁

目标：在 `cover_blocks` 和剩余 RMBench 任务完成或明确阻断后，重建 RMBench 结果矩阵，处理 baseline/reported-only 边界，做差距分析并给出可声明的复现范围。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P9-T1 | 建立 RMBench baseline/参数量目标表 | P5-T1、P8-T4 | `repro/chronos_rmb/reports/rmbench_baseline_scope.md` | 覆盖 DP、ACT、pi0.5、X-VLA、Mem-0、Chronos 的来源、参数量、代码状态和是否可本地复现；不得把 reported-only 当成本地复现 | |
| P9-T2 | 重建 RMBench 结果矩阵和 Table V | P8-T4、P9-T1 | `repro/chronos_rmb/reports/rmbench_results_matrix.md`、`repro/chronos_rmb/reports/rmbench_table_v.md` | 覆盖 `cover_blocks`、剩余 6 个 RMBench tasks、本地 Chronos、可复现 baseline、reported-only baseline、官方目标和证据路径 | |
| P9-T3 | 做 RMBench 差距和失败原因分析 | P9-T2 | `repro/chronos_rmb/reports/rmbench_discrepancy_analysis.md` | 按数据缺口、配置缺口、训练预算、eval 方差、实现差异、reported-only baseline 分类 | |
| P9-T4 | 确认 RMBench 复现声明边界 | P9-T3 | `repro/chronos_rmb/reports/rmbench_reproducibility_claims.md` | 明确哪些 RMBench 结果已复现、哪些只是 smoke、哪些 reported-only、哪些未复现 | |

## Phase 8：剩余 RMBench 任务 Chronos 训练和评估复现

目标：在 `cover_blocks` 单任务论文级复现完成或明确阻断后，再把路线扩展到 Table V 其余 6 个 RMBench memory-dependent tasks，并产出可聚合成功率。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P8-T1 | 参数化剩余 6 任务 Chronos 训练/eval wrapper | P7-T4 | `repro/chronos_rmb/scripts/`、`repro/chronos_rmb/configs/` | `task_name`、data/scaler/checkpoint/log/eval output 可由 overlay 控制，官方 Chronos 代码未被修改 | |
| P8-T2 | 训练剩余 6 个 Table V tasks | P8-T1 | `repro/chronos_rmb/outputs/` 下 per-task checkpoint/log | 每个任务有训练日志、loss、checkpoint；长训练需用户明确授权并记录资源消耗 | |
| P8-T3 | 剩余 6 任务跑论文级 eval trials | P8-T2 | per-task eval 日志和 `_result.txt` | 每个任务按论文目标完成 100 evaluation trials，或明确失败/资源不足/配置缺失原因 | |
| P8-T4 | 汇总剩余 6 任务 Chronos 结果 | P8-T3 | `repro/chronos_rmb/reports/rmbench_remaining_tasks_results.md` | 生成剩余 6 任务成功率、日志/checkpoint/result 索引，并与 `cover_blocks` 结果可合并 | |

## Phase 7：剩余 RMBench 任务数据下载、split 和 scaler 就绪

目标：在 `cover_blocks` 单任务论文级复现完成或明确阻断后，再为 Table V 其余 6 个 RMBench memory-dependent tasks 建立可训练、可评估的数据和 scaler 基线。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P7-T1 | 审计并下载剩余 6 任务公开 `demo_clean` 数据 | P6-T4 | `repro/chronos_rmb/reports/rmbench_remaining_data_audit.md` | 覆盖 `rearrange_blocks`、`put_back_block`、`swap_blocks`、`swap_T`、`battery_try`、`press_button` 的下载状态、episode 数和 HDF5 schema；生成物不提交 Git | |
| P7-T2 | 为剩余 6 任务准备 split 或重采集计划 | P7-T1 | per-task data manifest / recollection plan | 每任务明确 public-download、local-recollect 或 blocked 路线；不在未验证 pointcloud 前进入训练 | |
| P7-T3 | 为剩余 6 任务生成/验证 scaler 和 Dataset/collate | P7-T2 | per-task scaler、`repro/chronos_rmb/reports/rmbench_remaining_data_smoke.md` | 每任务 Dataset 和 collate 可消费 `[L, N, 6]` 点云，scaler 与训练路径一致 | |
| P7-T4 | 固化剩余 6 任务数据路径索引 | P7-T3 | `repro/chronos_rmb/configs/rmbench_remaining_data_paths.env`、manifest | 所有 remaining-task train/test/scaler 路径可由 overlay 引用 | |

## Phase 6：`cover_blocks` 单任务论文级复现

目标：先把当前已跑通 smoke 的 `cover_blocks demo_clean` 推进到可报告的单任务论文级复现，确认数据、scaler、长训练、checkpoint 和 100-trial eval 链路，再扩展到剩余 RMBench 任务。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P6-T1 | 固化 `cover_blocks` 论文级训练/eval 配置和预算门禁 | P5-T3 | `repro/chronos_rmb/reports/cover_blocks_repro_plan.md`、`repro/chronos_rmb/configs/` | 明确数据、scaler、训练时长授权、checkpoint、100-trial eval、停止条件和输出路径；官方代码未被修改 | |
| P6-T2 | 运行 `cover_blocks` 论文级 Chronos 训练 | P6-T1 | `repro/chronos_rmb/outputs/` 下 `cover_blocks` checkpoint/log | 有训练日志、loss、checkpoint；长训练必须由用户明确授权并记录资源消耗 | |
| P6-T3 | 运行 `cover_blocks` 100-trial eval | P6-T2 | eval 日志、`_result.txt`、失败诊断 | 按论文目标完成 100 evaluation trials，或明确失败/资源不足/配置缺失原因 | |
| P6-T4 | 汇总 `cover_blocks` 单任务复现结论 | P6-T3 | `repro/chronos_rmb/reports/cover_blocks_repro_result.md` | 有命令、commit、数据、scaler、checkpoint、eval 结果、与 Table V `96%` 目标对照和是否进入剩余任务阶段的结论 | |

## Phase 5：RMBench 目标矩阵和复现资源审计

目标：把“RMBench 基准复现”拆成可执行目标、资源门禁和阶段依赖，避免直接把 smoke 结果汇报成 RMBench 论文数值复现。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P5-T1 | 抽取 RMBench 表格、图和指标目标 | P4-T3 | `repro/chronos_rmb/reports/paper_reproduction_scope.md` | 覆盖 RMBench Table V、RMBench qualitative/representation targets、指标定义、trial 数、任务列表和目标结果 | 2026-07-08 完成 |
| P5-T2 | 建立 RMBench 公开资源与本地能力差距矩阵 | P5-T1 | `repro/chronos_rmb/reports/paper_reproduction_scope.md` | 区分当前可执行、需重采集、需外部 baseline、reported-only 和 blocked 项 | 2026-07-08 完成 |
| P5-T3 | 制定 RMBench 复现预算和执行门禁 | P5-T2 | `repro/chronos_rmb/reports/rmbench_execution_plan.md` | 明确长训练、完整 benchmark、baseline 复现的授权、预计耗时、硬件和停止条件 | 2026-07-08 完成 |

## Phase 4：本地 checkpoint 的 RMBench eval 烟测

目标：用训练烟测产出的本地 checkpoint 启动少量 RMBench eval，并留下可诊断结果。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P4-T1 | 准备 eval overlay 配置 | P3-T3 | `repro/chronos_rmb/configs/deploy_policy.local.yml` | checkpoint、data、output 路径明确，官方 `deploy_policy.yml` 未被修改 | 2026-07-07 完成 |
| P4-T2 | 跑 1-5 个 episode eval 烟测 | P4-T1 | eval 日志、`_result.txt` 或失败日志 | eval 可启动并写出结果，或明确卡在依赖、资产、路径、仿真哪一层 | 2026-07-07 完成 |
| P4-T3 | 记录 eval 烟测结论 | P4-T2 | `repro/chronos_rmb/reports/eval_smoke.md` | 有命令、环境、checkpoint、episode 数、输出路径和失败原因 | 2026-07-07 完成 |

## Phase 3：Chronos 短训练烟测

目标：通过 overlay 跑通 1 epoch / 小 batch 训练，验证训练入口、loss、checkpoint 保存链路。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P3-T1 | 准备训练 overlay wrapper 和最小配置 | P2-T7 | `repro/chronos_rmb/scripts/train_smoke.py`、`repro/chronos_rmb/configs/train_smoke.local.yml`、`repro/chronos_rmb/reports/train_smoke_handoff.md` | 训练参数、数据路径、输出路径可由 overlay 控制，官方训练脚本未被修改；已完成 dry-run 结构检查，训练运行证据见 P3-T2/P3-T3 | 2026-07-07 完成 |
| P3-T2 | 跑 1 epoch / 小 batch 训练烟测 | P3-T1 | `repro/chronos_rmb/outputs/` 下 checkpoint/log | 能打印 train/val loss，并生成 `last.ckpt` 或明确失败原因 | 2026-07-07 完成 |
| P3-T3 | 验证本地 checkpoint 可加载 | P3-T2 | `repro/chronos_rmb/reports/train_smoke.md` | checkpoint 路径、模型加载入口、关键配置来源明确 | 2026-07-07 完成 |

进入 Phase 3 前必须先完成 Phase 2 的本地数据补齐任务：补齐到 55 个 `cover_blocks demo_clean` episode，形成 `50 train / 5 test` split，并确认 `pointcloud` 为官方 collate 可消费的 `[L, N, 6]`，优先目标为 `[L, 1024, 6]`。该前置条件已于 2026-07-07 基于本地重采集数据完成；Phase 3 应使用 `repro/chronos_rmb/outputs/recollected_data` 下的 split 和 scaler。`Chronos` conda 环境已补齐 Phase 2 Dataset import 所需的 `scipy` 和 headless `cv2`。

## Phase 2：RMBench 数据 split、本地重采集和 scaler 就绪

目标：确认 `cover_blocks demo_clean` 数据可被当前 Chronos Dataset 消费；在当前公开 HDF5 数量不足且点云为空的前提下，先补齐文档证据，再通过本地重采集得到可进入 Phase 3 的 55 条非空点云数据，并生成或定位训练所需 scaler。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P2-T1 | 校验并整理下载数据 split | P1-T4 | `repro/chronos_rmb/data_manifest.md` | `train/*.hdf5` 和 `test/*.hdf5` 数量、字段、路径明确 | 2026-07-06 完成 |
| P2-T2 | 检查 Dataset 读取字段和 shape | P2-T1 | `repro/chronos_rmb/reports/data_smoke.md` | Dataset 能找到 train HDF5，并输出 obs/action/pointcloud shape 或明确 schema 差异 | 2026-07-06 完成 |
| P2-T3 | 生成或定位 `cover_blocks demo_clean` scaler | P2-T2 | `scaler_cover_blocks_ee_3d.pth` 或 overlay scaler 输出 | scaler 与当前数据字段兼容，训练配置能引用该路径 | 2026-07-06 完成 |
| P2-T4 | 补齐数据阻断报告和本地重采集计划 | P2-T3 | `repro/chronos_rmb/reports/data_recollection_plan.md` | 记录当前 50/55、空 `pointcloud`、不可由 `_traj_data` 重建点云的证据；明确不新增官方数据复核任务，Phase 3 前先本地重采集补齐 | 2026-07-07 完成 |
| P2-T5 | 准备本地重采集 overlay 配置和 wrapper | P2-T4 | `repro/chronos_rmb/configs/recollect_demo_clean.local.yml`、`repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py` | 配置从官方 `demo_clean.yml` 复制并最小改动，输出写入 overlay 或外部数据路径；官方 `RMBench/task_config/demo_clean.yml` 和采集源码未被修改 | 2026-07-07 完成 |
| P2-T6 | 本地重采集 55 条 `cover_blocks demo_clean` 数据 | P2-T5 | 本地重采集 HDF5、video、轨迹缓存或失败报告 | 产出 55 个 episode，或明确失败卡在依赖、assets、渲染、物理仿真、路径哪一层；生成物不提交 Git | 2026-07-07 完成 |
| P2-T7 | 校验重采集数据 split、点云和 scaler | P2-T6 | `repro/chronos_rmb/data_manifest.md`、`repro/chronos_rmb/reports/data_smoke.md`、`scaler_cover_blocks_ee_3d.pth` 或 overlay scaler 输出 | 基于重采集数据形成 `50 train / 5 test` split；Dataset 和 collate 通过；`pointcloud` 为 `[L, N, 6]` 且目标为 `[L, 1024, 6]`；scaler 与训练路径一致 | 2026-07-07 完成 |

## Phase 1：环境、assets 和数据获取

目标：把运行 Chronos/RMBench smoke 所需的 Python/CUDA 依赖、assets、HDF5 数据放到可验证路径。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P1-T1 | 建立 Chronos 环境并验证 CUDA/Mamba | P0-T2 | `repro/chronos_rmb/env_check.md` | `torch.cuda.is_available()`、`mamba_ssm`、`causal_conv1d` 可导入 | 2026-07-06 完成 |
| P1-T2 | 确认官方下载入口和本地目标路径 | P1-T1 | `repro/chronos_rmb/reports/download_plan.md` | assets、data、output 的实际路径和 env var 来源明确 | 2026-07-06 完成 |
| P1-T3 | 下载或定位 RMBench assets | P1-T2 | 本地 `RMBench/assets/` 或外部 assets 路径记录 | RMBench eval 所需 assets 可找到 | 2026-07-06 完成 |
| P1-T4 | 下载或定位 `cover_blocks demo_clean` HDF5 数据 | P1-T2 | 本地 `RMBench/data/` 或 `CHRONOS_DATA_ROOT` 记录 | `cover_blocks/demo_clean` HDF5 可找到，路径不靠 README 猜测 | 2026-07-06 完成 |

## Phase 0：仓库治理、overlay 和 Agent 工作流

目标：建立本地复现工作的可写边界、事实来源、overlay 区域和项目级 Agent skills。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P0-T1 | 建立仓库维护入口和当前决策文档 | 无 | `phase_plan.md`、`REPO_MAP.md`、`CURRENT_DECISIONS.md` | 人和 Agent 能明确当前主线、文档状态、可写/只读边界 | 2026-07-06 完成 |
| P0-T2 | 建立本地复现 overlay 目录和输出忽略规则 | P0-T1 | `repro/chronos_rmb/`、本地 ignore 规则 | wrapper、配置、报告、输出路径分离；生成物不进入 Git | 2026-07-06 完成 |
| P0-T3 | 安装项目级 Codex skills 和 mattpocock adapter 子集 | P0-T1 | `.agents/skills/` | 项目级 skills 可自动触发，覆盖 repo map、data smoke、train/eval smoke、review guard 和 mattpocock research/debug/review adapter | 2026-07-06 完成 |

## 更新规则

- 阶段是小目标，不是任务容器编号；同一小目标下的若干小任务必须放在同一阶段。
- 一个较大的任务如果需要独立验收，可以单独成为一个阶段，但该阶段内仍要拆出具体任务。
- 任务完成后只在对应行的“是否完成”列填写完成标记或简短日期；未完成保持空白。
- 如果任务拆分，新增子任务应保持同一阶段号，例如 `P3-T4`。
- 阶段状态以本文档为准；实验事实和失败原因应落到 `repro/chronos_rmb/reports/` 或对应记录文件。

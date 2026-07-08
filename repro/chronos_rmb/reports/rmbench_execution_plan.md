# Chronos RMBench 复现预算和执行门禁

检查日期：2026-07-08

## 定位

本文件对应 `phase_plan.md` 的 `P5-T3`：为 Phase 6-10 制定执行门禁、授权边界、预计资源、停止条件和输出索引。本文不是运行日志；具体命令结果应写入后续阶段的报告文件。

## 当前输入

| 输入 | 状态 |
|---|---|
| 本地 `cover_blocks demo_clean` 数据 | 已有 55 条重采集、50/5 split、pointcloud `[L, 1024, 6]` |
| `cover_blocks` scaler | 已生成并被训练/eval smoke 使用 |
| `cover_blocks` 短训练 | 已完成 1 epoch / 小 batch smoke，并生成 `last.ckpt` |
| `cover_blocks` eval smoke | 已完成 1 episode，写出 `_result.txt`，结果 `0/1` success |
| 其余 6 个 Table V 任务 | 目标已登记，数据/scaler/train/eval 未审计 |
| baseline | 目标已登记，除论文 reported 数值外未复现 |

## 总原则

- 官方 `README.md` 和 `RMBench/**` 默认只读。
- 配置修改只写入 `repro/chronos_rmb/configs/` 副本。
- wrapper、报告、输出索引优先写入 `repro/chronos_rmb/`。
- 长训练、完整 100-trial eval、baseline 训练/eval、剩余任务数据下载或重采集都需要用户逐次明确授权。
- smoke、dry-run、import-only、路径检查、短 Dataset/collate 检查可作为阶段验证运行，但不得冒充论文数值复现。

## 执行门禁矩阵

| Gate | 覆盖阶段 | 允许默认执行 | 需要明确授权 | 通过条件 | 停止条件 |
|---|---|---|---|---|---|
| G1 `cover_blocks` 论文级复现门禁 | Phase 6 | dry-run、路径检查、模型加载预检、1-5 episode eval smoke | `cover_blocks` 长训练、100 evaluation trials | `cover_blocks` 数据、scaler、训练日志、checkpoint、eval result 和输出路径明确 | OOM、NaN loss、无 checkpoint、eval result 缺失、需要改官方 Chronos 源码 |
| G2 剩余任务数据审计 | Phase 7 | 只读路径检查、HDF5 schema 抽查、Dataset/collate import、scaler dry-run | 下载大量数据、重采集、多进程长时间采集 | 剩余任务 episode 数、train/test split、pointcloud shape、scaler 路径明确 | 数据缺失、pointcloud 为空或非 `[L, N, 6]`、Dataset/collate 失败、官方代码必须改动才可继续 |
| G3 剩余任务数据补齐 | Phase 7 | 生成 overlay manifest、准备 wrapper/config 副本 | 每任务重采集、长时间下载、覆盖已有大文件 | 生成或定位剩余任务可训练数据和 scaler | 采集卡住、资产路径缺失、仿真/渲染错误持续复现、输出未进入 overlay |
| G4 剩余任务 Chronos 训练/eval | Phase 8 | dry-run、1 epoch / 小 batch 校准、checkpoint 路径预检、1-5 episode eval smoke | 剩余任务论文级长训练、每任务 100 evaluation trials | loss、checkpoint、`_result.txt`、terminal log、seed/trial 数、配置和 commit 可追溯 | OOM、NaN loss、无 checkpoint、仿真卡死、模型加载失败、result 文件缺失 |
| G5 baseline | Phase 9 | 阅读官方/论文资料、建立 reported-only 表 | 训练或评估 DP/ACT/pi0.5/X-VLA/Mem-0，下载外部 checkpoint | 每个 baseline 被标为 reproduced 或 reported-only，证据路径明确 | 依赖不可得、外部许可不清、硬件预算不满足、命令需要改官方源文件 |
| G6 表格/图示 | Phase 9 | 聚合已有日志、生成报告草表 | 重新跑缺失长任务 | 表格数值、差距原因、claim 边界可追溯 | 缺少关键日志或 result 文件，无法区分 smoke 与论文级结果 |

## 预算和硬件预估

当前仓库没有提供完整论文级训练预算或预训练 checkpoint；下表是执行计划预算，不是已验证耗时。具体耗时必须由后续阶段用运行日志回填。

| 工作 | 硬件/环境 | 预计耗时 | 依据和限制 |
|---|---|---|---|
| Phase 6 `cover_blocks` 论文级训练 | CUDA GPU；建议独占 GPU；输出写入 overlay | 预计数小时级或更长，需校准后给出预算 | 当前 release 未给完整训练时长；必须用户授权 |
| Phase 6 `cover_blocks` 100-trial eval | CUDA GPU + SAPIEN/RMBench 仿真 | 预计数小时级，需 1-5 episode smoke 外推 | 必须用户授权；结果方差不应由单 seed smoke 推断 |
| Phase 7 剩余任务数据审计 | CPU + Chronos conda env；Dataset/collate 需要 Python 依赖 | 数分钟到 1 小时/任务 | 基于只读 HDF5/schema/Dataset 检查；不含下载/重采集 |
| Phase 7 剩余任务 scaler 生成 | CPU/GPU 取决于脚本实际路径；需要可读 train split | 数分钟到数十分钟/任务 | `cover_blocks` 已通过；其他任务未验证 |
| Phase 7 剩余任务重采集单任务 55 episodes | GPU + 仿真/渲染/Curobo assets | 需要单独估时；先做 1 episode 校准 | `cover_blocks` 已证明 wrapper 路线可行，但不同任务物理和渲染风险不同 |
| Phase 8 剩余任务训练/eval | CUDA GPU + PyTorch + mamba_ssm + causal_conv1d + RMBench 仿真 | 每任务需单独估时 | 先短校准，再请求论文级训练和 100-trial eval 授权 |
| Phase 9 baseline 复现 | 取决于方法；大型 VLA/baseline 可能需要额外 GPU/外部 checkpoint | 未估；先做代码/模型可得性审计 | reported-only 优先保留，不把不可复现项硬跑成失败 |

## 最小执行顺序

1. Phase 6 先复现 `cover_blocks`：固化训练/eval 配置，用户授权后跑论文级训练和 100-trial eval，并形成单任务结论。
2. 只有 `cover_blocks` 完成或明确阻断后，Phase 7 才下载/审计剩余 6 个任务的数据、split、pointcloud 和 scaler。
3. 对剩余任务数据不完整的项，区分 public-download、local-recollect、blocked 三类，并写入 remaining-task data audit。
4. 剩余任务数据和 scaler 通过后，Phase 8 再参数化 wrapper、训练、eval 并汇总剩余任务结果。
5. Baseline 和 reported-only 边界在 Phase 9 处理；能本地复现才标 reproduced，否则保持 reported-only。
6. Phase 9 再重建 Table V、Figure 7、Figure 8 或明确缺口；Phase 10 才整理最终汇报。

## 运行记录要求

| 字段 | 要求 |
|---|---|
| command | 完整命令、cwd、关键 env var |
| code state | commit 或明确的工作区状态说明 |
| data | task、split、episode 数、scaler 路径 |
| output | checkpoint/log/eval result/视频或关键帧路径 |
| budget | GPU、开始/结束时间、预计与实际耗时 |
| result | loss、success rate、失败原因或 blocked 原因 |
| boundary | 是否只使用 overlay；是否触碰官方只读区 |

## 输出路径策略

| 输出 | 路径策略 |
|---|---|
| `cover_blocks` 单任务计划/结果 | `repro/chronos_rmb/reports/cover_blocks_repro_plan.md`、`cover_blocks_repro_result.md` |
| remaining-task data manifest | `repro/chronos_rmb/reports/rmbench_remaining_data_audit.md` 或 per-task manifest |
| scaler | `repro/chronos_rmb/outputs/scalers/<task>_...pth` |
| training checkpoint/log | `repro/chronos_rmb/outputs/phase6_cover_blocks_train/` 或 `repro/chronos_rmb/outputs/phase8_<task>_train/` |
| eval result | `repro/chronos_rmb/outputs/phase6_cover_blocks_eval/` 或 `repro/chronos_rmb/outputs/phase8_<task>_eval/` |
| baseline report | `repro/chronos_rmb/reports/rmbench_baseline_*.md` |
| final matrices | `repro/chronos_rmb/reports/rmbench_table_v.md`、`rmbench_results_matrix.md` |

## 当前未验证前提

- 未验证 6 个非 `cover_blocks` Table V 任务的数据是否已存在于本机或官方下载缓存。
- 未验证每个任务的官方 task name 与论文表名之间是否完全一致；剩余任务应在 Phase 7 以本地数据目录和 eval 可启动性核对。
- 未验证完整训练超参和论文训练预算；不得用短训练 smoke 推导论文数值。
- 未验证 baseline 是否可在当前仓库直接运行；Phase 8 前全部 baseline 数值按 reported-only 处理。

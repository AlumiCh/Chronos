# Chronos 复现阶段计划

本文档是当前仓库的复现任务状态来源。执行顺序为 Phase 0 -> Phase 7；展示顺序按阶段号从大到小排列，便于优先查看最终交付目标。

| 任务编号 | 工作内容 | 依赖关系 | 交付文件 | 验收标准 | 是否完成 |
|---|---|---|---|---|---|
| P7-T1 | 整理复现实验记录和学长汇报版本 | P6-T1 | `repro/chronos_rmb/reports/` | 有 commit、环境、数据、命令、loss、checkpoint、eval 结果和失败原因 | |
| P6-T1 | 用本地 checkpoint 跑少量 RMBench eval 烟测 | P5-T1 | `repro/chronos_rmb/configs/deploy_policy.local.yml`、eval 日志 | 1-5 个 episode 可启动并写出 `_result.txt` 或明确失败原因 | |
| P5-T1 | 跑 1 epoch / 小 batch 训练烟测 | P4-T1 | `repro/chronos_rmb/scripts/train_smoke.py`、checkpoint/log | 能打印 train/val loss，并生成 `last.ckpt` | |
| P4-T1 | 生成 `cover_blocks demo_clean` scaler | P3-T1 | `scaler_cover_blocks_ee_3d.pth` 或 overlay 输出 | Dataset 找到 train HDF5，输出 obs/action/pointcloud shape | |
| P3-T1 | 校验并整理下载数据 split | P2-T1 | `repro/chronos_rmb/data_manifest.md` | `train/*.hdf5` 和 `test/*.hdf5` 数量、字段、路径明确 | |
| P2-T1 | 下载 RMBench assets/data | P1-T1 | 本地 `RMBench/assets/`、`RMBench/data/` | `aloha-agilex` assets 和 `cover_blocks/demo_clean` HDF5 可找到 | |
| P1-T1 | 建立 Chronos 环境并验证 CUDA/Mamba | P0-T1 | `repro/chronos_rmb/env_check.md` | `torch.cuda.is_available()`、`mamba_ssm`、`causal_conv1d` 可导入 | |
| P0-T2 | 安装项目级 Codex skills 和 mattpocock adapter 子集 | P0-T1 | `.agents/skills/` | 项目级 skills 可自动触发，覆盖 repo map、data smoke、train/eval smoke、review guard 和 mattpocock research/debug/review adapter | 2026-07-06 完成 |
| P0-T1 | 建立仓库维护入口、只读边界和 overlay 约定 | 无 | `phase_plan.md`、`REPO_MAP.md`、`CURRENT_DECISIONS.md` | 人和 Agent 能明确当前主线、文档状态、可写/只读边界 | 2026-07-06 完成 |

## 更新规则

- 任务完成后只在对应行的“是否完成”列填写完成标记或简短日期；未完成保持空白。
- 如果任务拆分，新增子任务应保持同一阶段号，例如 `P5-T2`。
- 阶段状态以本文档为准；实验事实和失败原因应落到 `repro/chronos_rmb/reports/` 或对应记录文件。

# Chronos 仓库地图

本文档用于让人类开发者和 AI Agent 快速判断哪些文件可以作为当前事实来源、哪些文件只是官方参考、哪些区域允许本地复现修改。除非用户明确授权，官方代码和配置原件保持只读。

## 推荐阅读顺序

1. `CURRENT_DECISIONS.md`：当前有效主线、边界和默认路径策略。
2. `phase_plan.md`：阶段任务、依赖关系、交付物和完成状态。
3. `REPO_MAP.md`：文档状态字段、仓库结构、只读/可写区域。
4. `.agents/skills/`：项目级 Codex skills，约束 Agent 自动触发的复现工作流。
5. `README.md`、`RMBench/README.md`：官方公开范围和 RMBench 原始说明。
6. `RMBench/policy/Chronos/`：官方 Chronos policy 代码，只读检索。
7. `repro/chronos_rmb/`：本地复现 overlay、配置副本、wrapper、日志和报告。

## 文档状态字段

| 字段 | 可选值 | 含义 |
|---|---|---|
| `doc_status` | `current` / `historical` / `deprecated` / `draft` / `needs_confirmation` | 文档是否可作为当前有效信息 |
| `truth_role` | `source_of_truth` / `navigation` / `upstream_reference` / `local_overlay` / `evidence` | 文档承担的事实角色 |
| `writable` | `yes` / `no` | 当前复现工作中 Agent 是否默认可编辑 |
| `last_verified` | `YYYY-MM-DD` | 最近一次核对日期 |
| `notes` | 简短说明 | 边界、用途或注意事项 |

## 状态登记

| 路径 | doc_status | truth_role | writable | last_verified | notes |
|---|---|---|---|---|---|
| `CURRENT_DECISIONS.md` | current | source_of_truth | yes | 2026-07-08 | 当前复现主线和有效决策；最新路线为先做 `cover_blocks` 单任务论文级复现，再扩展剩余任务 |
| `phase_plan.md` | current | source_of_truth | yes | 2026-07-08 | 阶段任务状态来源；Phase 6 改为 `cover_blocks` 优先，Phase 7-8 再做剩余任务数据下载和复现 |
| `REPO_MAP.md` | current | navigation | yes | 2026-07-08 | 仓库阅读顺序和状态登记 |
| `.agents/skills/*` | current | local_overlay | yes | 2026-07-06 | 项目级 Codex skills，只安装在本仓库 |
| `README.md` | current | upstream_reference | no | 2026-07-06 | 官方 release 范围，不记录本地进度 |
| `RMBench/README.md` | current | upstream_reference | no | 2026-07-06 | RMBench 原始说明 |
| `RMBench/policy/Chronos/*` | current | upstream_reference | no | 2026-07-06 | 官方 Chronos 代码，只读 |
| `RMBench/task_config/demo_clean.yml` | current | upstream_reference | no | 2026-07-06 | 官方配置原件，只读 |
| `RMBench/script/*` | current | upstream_reference | no | 2026-07-06 | 官方安装、下载、采集、评估入口，只读 |
| `RMBench/envs/*` | current | upstream_reference | no | 2026-07-06 | RMBench 仿真环境，只读 |
| `repro/chronos_rmb/` | current | local_overlay | yes | 2026-07-06 | 本地复现配置、wrapper、报告和可写工作区 |
| `repro/chronos_rmb/env_check.md` | current | evidence | yes | 2026-07-07 | Phase 1 T1 环境与 CUDA/Mamba 验证证据；已补充 Phase 3 Lightning/TensorBoard 训练入口依赖和当前 mamba-ssm pip check 残余风险 |
| `repro/chronos_rmb/reports/download_plan.md` | current | evidence | yes | 2026-07-06 | Phase 1 T2 官方下载入口和本地路径计划 |
| `repro/chronos_rmb/reports/assets_data_fetch.md` | current | evidence | yes | 2026-07-06 | Phase 1 T3/T4 assets 和 HDF5 获取状态 |
| `repro/chronos_rmb/scripts/prepare_phase2_data.py` | current | local_overlay | yes | 2026-07-06 | Phase 2 split、Dataset smoke 和 scaler 生成脚本 |
| `repro/chronos_rmb/configs/phase2_data_paths.env` | current | local_overlay | yes | 2026-07-07 | Phase 2 重采集 train/test/scaler 当前路径 |
| `repro/chronos_rmb/data_manifest.md` | current | evidence | yes | 2026-07-07 | Phase 2 重采集 55 条 HDF5、split、字段和路径 manifest |
| `repro/chronos_rmb/reports/data_smoke.md` | current | evidence | yes | 2026-07-07 | Phase 2 重采集 Dataset、collate、点云和 scaler 证据 |
| `repro/chronos_rmb/reports/data_recollection_plan.md` | current | evidence | yes | 2026-07-07 | Phase 2 P2-T4 数据阻断和本地重采集计划 |
| `repro/chronos_rmb/reports/recollection_run_handoff.md` | current | evidence | yes | 2026-07-07 | Phase 2 P2-T6 运行前交接命令和进度输出说明 |
| `repro/chronos_rmb/configs/recollect_demo_clean.local.yml` | current | local_overlay | yes | 2026-07-07 | Phase 2 P2-T5 本地重采集配置副本 |
| `repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py` | current | local_overlay | yes | 2026-07-07 | Phase 2 P2-T5 本地重采集 wrapper；默认含 asset overlay、runtime shim、stride sampler、denoiser override 和 ffmpeg bridge |
| `repro/chronos_rmb/runtime_shims/` | current | local_overlay | yes | 2026-07-07 | 本地重采集 runtime compatibility shim；当前用于 Curobo v0.7.8 与 `warp-lang` API 兼容 |
| `repro/chronos_rmb/configs/train_smoke.local.yml` | current | local_overlay | yes | 2026-07-07 | Phase 3 P3-T1 训练 smoke 最小配置；控制本地 split、scaler、epoch、batch、输出路径 |
| `repro/chronos_rmb/scripts/train_smoke.py` | current | local_overlay | yes | 2026-07-07 | Phase 3 P3-T1 训练 smoke wrapper；复用官方 Chronos Dataset、collate、MambaConfig、LightningModule 和 callback，不修改官方训练脚本 |
| `repro/chronos_rmb/reports/train_smoke_handoff.md` | current | evidence | yes | 2026-07-07 | Phase 3 训练运行前交接命令、首次失败和 wrapper 修正记录 |
| `repro/chronos_rmb/reports/train_smoke.md` | current | evidence | yes | 2026-07-07 | Phase 3 P3-T2/P3-T3 训练完成、loss、checkpoint 保存和 checkpoint 加载验证证据 |
| `repro/chronos_rmb/configs/deploy_policy.local.yml` | current | local_overlay | yes | 2026-07-07 | Phase 4 P4-T1 eval smoke deploy 配置；指向 Phase 3 checkpoint、本地 scaler 和 overlay 输出 |
| `repro/chronos_rmb/configs/eval_task_config.local.yml` | current | local_overlay | yes | 2026-07-07 | Phase 4 eval task 配置副本；基于 `RMBench/task_config/demo_clean.yml`，关闭 eval video 并使用 overlay 输出 |
| `repro/chronos_rmb/scripts/eval_smoke.py` | current | local_overlay | yes | 2026-07-07 | Phase 4 eval smoke wrapper；限制 1-5 episode，输出写入 overlay，复用 runtime shim、asset overlay、stride pointcloud sampler 和 denoiser override |
| `repro/chronos_rmb/reports/eval_smoke.md` | current | evidence | yes | 2026-07-07 | Phase 4 P4-T2/P4-T3 eval smoke 完成记录；1 episode 可跑完并写出 `_result.txt`，结果 `0/1` success |
| `repro/chronos_rmb/reports/paper_reproduction_scope.md` | current | evidence | yes | 2026-07-08 | Phase 5 P5-T1/P5-T2；RMBench Table V、Figure 7/Figure 8、指标、任务列表和资源差距矩阵；后续路线已同步为 `cover_blocks` 优先 |
| `repro/chronos_rmb/reports/rmbench_execution_plan.md` | current | evidence | yes | 2026-07-08 | Phase 5 P5-T3；长训练、完整 eval、baseline 复现的授权、预算、硬件和停止条件门禁；后续路线已同步为 `cover_blocks` 优先 |

## 目录结构概览

| 路径 | 作用 | 当前边界 |
|---|---|---|
| `README.md` | Chronos 官方说明，声明当前 release 和 coming soon 范围 | 只读 upstream reference |
| `RMBench/` | 官方随仓库提供的 RMBench 环境、数据/资产下载入口和 policy 目录 | 只读源码区；数据/资产下载产物不提交 |
| `RMBench/policy/Chronos/` | Chronos 训练、数据集、模型、controller、deploy/eval 入口 | 只读源码区 |
| `RMBench/task_config/` | RMBench 任务配置 | 只读配置原件 |
| `RMBench/data/` | RMBench 数据下载目标之一 | 本地数据区，不提交 |
| `RMBench/assets/` | RMBench assets 下载目标之一 | 本地资产区，不提交 |
| `.agents/skills/` | 项目级 Codex skills 和 mattpocock adapter 子集 | 可写项目维护区；不写系统级 skills |
| `repro/chronos_rmb/configs/` | 本地配置副本，例如 deploy/training smoke 配置 | 可写 overlay |
| `repro/chronos_rmb/scripts/` | 本地路径参数化 wrapper 和烟测脚本 | 可写 overlay |
| `repro/chronos_rmb/reports/` | 环境检查、数据 manifest、训练/评估记录、汇报材料 | 可写 overlay |
| `repro/chronos_rmb/outputs/` | 本地 checkpoint、日志、eval 输出等大文件 | 可写但不提交 |

## 只读和可写规则

- 默认可编辑：`CURRENT_DECISIONS.md`、`phase_plan.md`、`REPO_MAP.md`、`.agents/skills/**`、`repro/chronos_rmb/**`。
- 默认不可编辑：`README.md`、`RMBench/policy/Chronos/**`、`RMBench/script/**`、`RMBench/task_config/**`、`RMBench/envs/**`。
- 如果必须调整官方配置，先复制到 `repro/chronos_rmb/configs/`，再由 overlay wrapper 引用副本。
- 如果必须对官方代码做 bug fix，应先在计划或 issue 里说明原因、风险和最小 diff，得到用户明确授权后再改。

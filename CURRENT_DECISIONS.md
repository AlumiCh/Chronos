# Chronos 当前决策

本文档记录当前复现工作的有效主线和工程边界。后续 Agent 应先读本文档，再读 `phase_plan.md` 和 `REPO_MAP.md`。

## 当前有效主线

- 最小目标：先跑通官方当前公开代码的 `RMBench cover_blocks demo_clean` 数据、scaler、短训练、少量评估闭环。
- 工程优先级：先补齐可被官方 3D collate 消费的 55 条本地重采集数据，再确认训练入口、checkpoint、评估入口能闭环；之后再讨论论文表格数值。
- 当前仓库公开范围：RMBench 版 Chronos policy、3D point-cloud policy、Mamba 历史编码、IMLE coarse prior、second-order acceleration refinement、RMBench training/eval entrypoints。

## 当前不做

- 不重写 Chronos 算法。
- 不直接修改官方 `RMBench/` 代码和配置原件。
- 不复现整篇论文全部表格。
- 不声明 ALOHA、RoboTwin 2.0、真实机器人部署、预训练 checkpoint 已经可复现；这些在官方 README 中属于 coming soon 或未随当前仓库公开。

## 路径和 overlay 策略

官方代码只读，路径通过 env var 或 overlay CLI wrapper 参数化。默认变量：

```bash
export CHRONOS_REPO_ROOT=/home/cuhk/Documents/LvChen/Chronos
export RMBENCH_ROOT=$CHRONOS_REPO_ROOT/RMBench
export CHRONOS_REPRO_ROOT=$CHRONOS_REPO_ROOT/repro/chronos_rmb
export CHRONOS_DATA_ROOT=$RMBENCH_ROOT/data/data
export CHRONOS_OUTPUT_ROOT=$CHRONOS_REPRO_ROOT/outputs
export CHRONOS_SCALER_PATH=$CHRONOS_OUTPUT_ROOT/scalers/scaler_cover_blocks_ee_3d.pth
```

`CHRONOS_DATA_ROOT` 已由本地 HDF5 路径确认：`$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/episode0.hdf5` 可打开。Phase 2 已将当前本地 50 个 HDF5 通过相对 symlink 整理为 smoke split：

- `$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/train/episode0.hdf5` 到 `episode39.hdf5`
- `$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/test/episode40.hdf5` 到 `episode49.hdf5`

注意：上游 `README.md` 示例写的是 55 条演示、`50 train / 5 test`；2026-07-06 通过 Hugging Face API 核对官方 `TianxingChen/RMBench` dataset 的 `data/cover_blocks/demo_clean/data` 路径，当前只公开 `episode0.hdf5` 到 `episode49.hdf5` 共 50 个文件，直接请求 `episode50.hdf5` 返回 404。因此这里是基于当前公开数据的本地 smoke split，不是论文正式 55 条 split。

Phase 2 scaler 已生成到 `$CHRONOS_SCALER_PATH`，并已在 `Chronos` conda 环境中完成 Dataset/scaler smoke。当前本地 HDF5 的 `pointcloud` 字段全为空 `[L, 0]`，官方 Dataset 可输出 `obs/actions/point_cloud` shape，但官方 collate 期望 `[L, N, 6]` 点云；进入训练烟测前必须先处理这个 schema 差异。当前阶段路线是不新增官方数据复核任务，跑通工程闭环前先通过本地重采集补齐 55 条非空点云数据。

## 运行策略

- 训练和评估烟测使用 overlay wrapper。
- Phase 3 训练烟测依赖本地重采集数据补齐完成，不使用当前空点云 HDF5 直接进入工程闭环。
- 不直接改以下官方文件：
  - `RMBench/policy/Chronos/train_par_3D_IMLE_EE.py`
  - `RMBench/policy/Chronos/M_dataset_robotwin3D_E.py`
  - `RMBench/policy/Chronos/deploy_policy.yml`
  - `RMBench/task_config/demo_clean.yml`
- 如需修改配置，复制到 `repro/chronos_rmb/configs/` 后修改副本。
- 训练输出、eval 输出、checkpoint、日志、大数据放到 `CHRONOS_OUTPUT_ROOT` 或本地数据目录，不提交 Git。

## Git 和 upstream 最佳实践

- 建议在分支 `repro/chronos-smoke` 上做本地复现治理和 wrapper 工作，保留 `main` 跟踪官方 upstream。
- 每次拉 upstream 前先运行 `git status --short`。
- 本地 docs/overlay 改动先 commit 或 stash，再拉官方更新。
- 生成数据、assets、checkpoint、logs、eval_result 不提交。优先写入本地 `.git/info/exclude`，避免改 upstream `.gitignore`。
- 如果团队需要共享忽略规则，只在 `repro/chronos_rmb/.gitignore` 管 overlay 输出，不改根 `.gitignore`。
- 如果 upstream 后续新增同名维护文档，优先保留 upstream 文件，再把本地内容迁移到 `repro/chronos_rmb/docs/` 或重新合并。

## Agent 默认编辑权限

默认允许编辑：

- `CURRENT_DECISIONS.md`
- `phase_plan.md`
- `REPO_MAP.md`
- `.agents/skills/**`
- `repro/chronos_rmb/**`

默认不允许编辑：

- `README.md`
- `RMBench/policy/Chronos/**`
- `RMBench/script/**`
- `RMBench/task_config/**`
- `RMBench/envs/**`

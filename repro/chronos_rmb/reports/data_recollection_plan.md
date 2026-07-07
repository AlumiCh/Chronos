# Phase 2 数据阻断和本地重采集计划

检查日期：2026-07-07

## 目标

对应 `phase_plan.md` 的 `P2-T4`：补齐数据阻断报告和本地重采集计划。

当前阶段不新增官方数据复核任务；跑通工程闭环前先通过本地重采集补齐 `cover_blocks demo_clean` 数据。

## 已确认阻断

当前可用的下载数据不能直接进入 Phase 3：

- 本地 `RMBench/data/data/cover_blocks/demo_clean/data` 只有 `episode0.hdf5` 到 `episode49.hdf5`，共 50 个 HDF5。
- 官方 README 和当前 `RMBench/task_config/demo_clean.yml` 期望 55 条演示，并按 `50 train / 5 test` 使用。
- 50 个本地 HDF5 的 `pointcloud` 均为空数组，Dataset 输出类似 `[L, 0]`。
- 官方 `parallel_collate_fn_3d` 期待点云形状可解包为 `[L, N, 6]`；当前数据会在 collate 阶段失败。
- 本地 `_traj_data/episode*.pkl` 只包含 `left_joint_path` 和 `right_joint_path`，不能重建真实 depth 或 pointcloud。

以上事实已记录在：

- `repro/chronos_rmb/data_manifest.md`
- `repro/chronos_rmb/reports/data_smoke.md`

## 重采集路线

P2-T5 使用 overlay 配置和 wrapper，不修改官方文件：

- 配置副本：`repro/chronos_rmb/configs/recollect_demo_clean.local.yml`
- wrapper：`repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py`
- 默认输出根目录：`repro/chronos_rmb/outputs/recollected_data`
- 实际 episode 输出目录：`repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean`

重采集目标：

- 产出 55 个 `cover_blocks demo_clean` episode。
- 保持 `data_type.depth: true`、`data_type.pointcloud: true`。
- 保持 `pcd_down_sample_num: 1024`。
- 生成 HDF5 后再由 P2-T7 做 `50 train / 5 test` split、Dataset/collate smoke 和 scaler 复核。

## 终端进度输出

重采集 wrapper 会在真实运行时显示两条 `tqdm` 进度条：

- `seed/planning`：55 条 seed/轨迹规划成功数。
- `hdf5/pointcloud`：55 条 HDF5 和 pointcloud 写出数。

同时保留官方 `collect_data.py` 的逐 episode 文本日志。需要实时监督时，使用 `conda run --no-capture-output`。

P2-T6 运行前交接命令记录在 `repro/chronos_rmb/reports/recollection_run_handoff.md`。

## 使用命令

先做 dry-run，验证 overlay 配置、输出路径和关键字段：

```bash
cd "$CHRONOS_REPO_ROOT"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos \
  python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py --dry-run
```

真实重采集入口：

```bash
cd "$CHRONOS_REPO_ROOT"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos \
  python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py --gpu-id 0
```

如需写到外部数据盘，使用：

```bash
python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py \
  --save-root /absolute/path/to/recollected_data
```

`--save-root` 是输出根目录，wrapper 会按 RMBench 规则追加 `cover_blocks/demo_clean`。

## 验收边界

P2-T4/P2-T5 只完成计划、配置和 wrapper 准备；不启动长时间仿真采集。

P2-T6 才负责真实重采集。如果 P2-T6 失败，报告应记录失败层级：依赖、assets、渲染、物理仿真、路径或其他运行时问题。

P2-T7 才能标记数据可进入 Phase 3；其验收必须包含：

- 55 个 episode HDF5。
- `50 train / 5 test` split。
- `pointcloud` 为 `[L, N, 6]`，目标为 `[L, 1024, 6]`。
- 官方 Dataset 和 collate 通过。
- scaler 与后续训练路径一致。

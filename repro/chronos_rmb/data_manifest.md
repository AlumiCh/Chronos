# Phase 2 数据 Manifest

检查日期：2026-07-06

## 目标

对应 `phase_plan.md` 的 `P2-T1`：校验并整理下载数据 split。

## 当前路径

| 项 | 值 |
|---|---|
| 仓库根目录 | `/home/cuhk/Documents/LvChen/Chronos` |
| `CHRONOS_DATA_ROOT` | `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data` |
| 任务数据目录 | `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data/cover_blocks/demo_clean/data` |
| train split | `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data/cover_blocks/demo_clean/data/train` |
| test split | `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data/cover_blocks/demo_clean/data/test` |

## Split 结果

本地下载包实际只有 `episode0.hdf5` 到 `episode49.hdf5`，共 50 个 HDF5。上游根 `README.md` 示例写的是 55 条演示、`50 train / 5 test`；2026-07-06 通过 Hugging Face API 核对官方 `TianxingChen/RMBench` dataset 的 `data/cover_blocks/demo_clean/data` 路径，当前只公开这 50 个文件，直接请求 `episode50.hdf5` 返回 404。因此本次只整理为 smoke 用的稳定 `40 train / 10 test` split，不声明为论文正式 55 条 split。

split 通过相对 symlink 创建，原始 HDF5 仍保留在平铺目录，未复制大文件：

- `train/episode0.hdf5` 到 `train/episode39.hdf5` -> `../episode*.hdf5`
- `test/episode40.hdf5` 到 `test/episode49.hdf5` -> `../episode*.hdf5`

`RMBench/data/**` 已由本地 `.git/info/exclude` 忽略，split symlink 不进入 Git。

## HDF5 抽查

抽查文件：

```text
RMBench/data/data/cover_blocks/demo_clean/data/episode0.hdf5
```

顶层 key：

```text
endpose
joint_action
observation
pointcloud
third_view_rgb
```

官方 `PointCloudTrajectoryDataset` 当前读取所需字段：

| 字段 | shape | dtype |
|---|---:|---|
| `endpose/left_endpose` | `[1005, 7]` | `float64` |
| `endpose/left_gripper` | `[1005]` | `float64` |
| `endpose/right_endpose` | `[1005, 7]` | `float64` |
| `endpose/right_gripper` | `[1005]` | `float64` |
| `pointcloud` | `[1005, 0]` | `float64` |

全量 50 个 episode 的 `pointcloud` 最后一维均为 0；抽查 `episode0.hdf5` 也没有 depth dataset，说明当前公开 HDF5 与当前 `RMBench/task_config/demo_clean.yml` 中 `depth: true`、`pointcloud: true` 的配置不完全一致。这会影响后续训练 batch，详见 `repro/chronos_rmb/reports/data_smoke.md`。

## 复现命令

```bash
cd /home/cuhk/Documents/LvChen/Chronos
conda run -n Chronos env PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 python repro/chronos_rmb/scripts/prepare_phase2_data.py
```

## 结论

`P2-T1` 已完成：`train/*.hdf5` 和 `test/*.hdf5` 数量、字段、路径已明确，且 split 可重复生成。

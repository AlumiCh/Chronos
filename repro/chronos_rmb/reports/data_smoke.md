# Phase 2 Dataset 和 Scaler Smoke

检查日期：2026-07-07

## 目标

- `P2-T6`：确认本地重采集已经产出 55 条 `cover_blocks demo_clean` 数据。
- `P2-T7`：确认基于重采集数据的 `50 train / 5 test` split、官方 Dataset、官方 collate 和 scaler 链路可用。

## 使用命令

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/prepare_phase2_data.py --data-root repro/chronos_rmb/outputs/recollected_data --train-count 50 --test-count 5 --num-workers 0
```

脚本：

```text
repro/chronos_rmb/scripts/prepare_phase2_data.py
```

## 数据输入

| 项 | 值 |
|---|---|
| `CHRONOS_DATA_ROOT` | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data` |
| 任务数据目录 | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean/data` |
| HDF5 数量 | 55 |
| train split | 50 |
| test split | 5 |

## 全量 HDF5 点云检查

元数据检查确认：

- `data/episode0.hdf5` 到 `data/episode54.hdf5` 全部存在。
- `video/episode0.mp4` 到 `video/episode54.mp4` 全部存在。
- `_traj_data/episode0.pkl` 到 `_traj_data/episode54.pkl` 全部存在。
- 55 个 HDF5 的 `pointcloud` 均为三维数组 `[L, 1024, 6]`。
- episode 长度范围为 `996` 到 `1073`。
- 点云 schema 异常数量为 `0`。

抽查 `episode0.hdf5`：

| 字段 | shape | dtype |
|---|---:|---|
| `endpose/left_endpose` | `[1048, 7]` | `float64` |
| `endpose/left_gripper` | `[1048]` | `float64` |
| `endpose/right_endpose` | `[1048, 7]` | `float64` |
| `endpose/right_gripper` | `[1048]` | `float64` |
| `pointcloud` | `[1048, 1024, 6]` | `float32` |

## Dataset 读取结果

官方 `PointCloudTrajectoryDataset` 能找到 split 后的 HDF5：

```text
[train] Found 50 trajectories for 3D EE processing.
[test] Found 5 trajectories for 3D EE processing.
```

首个 train item shape：

| 输出 | shape | dtype | finite |
|---|---:|---|---|
| `obs` | `[1048, 16]` | `float32` | true |
| `actions` | `[1048, 16, 16]` | `float32` | true |
| `point_cloud` | `[1048, 1024, 6]` | `float32` | true |
| `mask` | `[1048]` | `bool` | true |

官方 `parallel_collate_fn_3d` 通过：

| 输出 | shape | dtype | finite |
|---|---:|---|---|
| `obs` | `[2, 1073, 16]` | `float32` | true |
| `actions` | `[2, 1073, 16, 16]` | `float32` | true |
| `point_cloud` | `[2, 1073, 1024, 6]` | `float32` | true |
| `mask` | `[2, 1073]` | `bool` | true |

这说明此前公开 50 条数据中的 `pointcloud=[L,0]` 阻断已经通过本地重采集解决。

## Scaler 结果

scaler 由官方 `PointCloudTrajectoryDataset.fit_scaler()` 在重采集 train split 上重新生成。该 scaler 只依赖 16 维 EE obs/action 字段，不依赖点云字段，但本次验证同时确认加载 scaler 后 Dataset 仍输出非空点云。

| 项 | 值 |
|---|---|
| scaler 路径 | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/scalers/scaler_cover_blocks_ee_3d.pth` |
| 文件大小 | `21091` bytes |
| mean key 数 | `32` |
| std key 数 | `32` |
| 加载后首个 item `point_cloud` | `[1048, 1024, 6]` |
| 加载后首个 item finite | true |

路径已同步到：

```text
repro/chronos_rmb/configs/phase2_data_paths.env
```

## 关于重采集末尾 scene_info 报错

该报错来自官方采集完成后的 instruction 生成脚本读取旧 `save_path: /home/sutai/data/`，不来自 HDF5、video、pointcloud、Dataset、collate 或 scaler 链路。当前本地重采集输出目录实际存在 `scene_info.json`，且数据侧验证已通过。因此它不阻断 Phase 2 数据闭环；后续如需要 instruction JSON，可单独做 overlay 生成脚本处理。

## 结论

- `P2-T6` 已满足：55 条本地重采集 episode 已产出，HDF5/video/轨迹缓存齐全。
- `P2-T7` 已满足：基于重采集数据形成 `50 train / 5 test` split；官方 Dataset 和 `parallel_collate_fn_3d` 通过；点云为 `[L, 1024, 6]`；scaler 已重新生成并可加载。

下一步可以进入 Phase 3：准备 Chronos 短训练 overlay wrapper 和最小配置。

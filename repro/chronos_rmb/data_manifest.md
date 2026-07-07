# Phase 2 数据 Manifest

检查日期：2026-07-07

## 目标

对应 `phase_plan.md` 的 `P2-T6` 和 `P2-T7`：确认本地重采集的 `cover_blocks demo_clean` 数据已经补齐到 55 条，并形成可供 Chronos 训练烟测使用的 `50 train / 5 test` split。

## 当前有效数据路径

| 项 | 值 |
|---|---|
| 仓库根目录 | `/home/fly/文档/LvChen_workspace/Chronos` |
| 当前 `CHRONOS_DATA_ROOT` | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data` |
| 任务数据目录 | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean/data` |
| train split | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean/data/train` |
| test split | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean/data/test` |
| scaler | `/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/scalers/scaler_cover_blocks_ee_3d.pth` |

路径配置已同步到：

```text
repro/chronos_rmb/configs/phase2_data_paths.env
```

## 本地重采集产物

元数据检查结果：

| 产物 | 数量 | 说明 |
|---|---:|---|
| `data/episode*.hdf5` | 55 | `episode0.hdf5` 到 `episode54.hdf5` 全部存在 |
| `video/episode*.mp4` | 55 | `episode0.mp4` 到 `episode54.mp4` 全部存在 |
| `_traj_data/episode*.pkl` | 55 | seed/planning 轨迹缓存全部存在 |
| `seed.txt` | 55 | 55 个 seed |
| `scene_info.json` | 存在 | 与重采集输出同目录 |
| `language_annotation.json` | 存在 | 与重采集输出同目录 |

全量 HDF5 schema 检查：

| 项 | 结果 |
|---|---|
| 缺失 HDF5 | 无 |
| 缺失 video | 无 |
| 缺失 `_traj_data` | 无 |
| 点云 schema 异常 | 0 |
| episode 长度范围 | 996 到 1073 |
| 点云 shape | 所有文件均为 `[L, 1024, 6]` |

抽查文件：

```text
repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean/data/episode0.hdf5
```

顶层 key：

```text
endpose
joint_action
observation
pointcloud
```

官方 `PointCloudTrajectoryDataset` 当前读取所需字段：

| 字段 | shape | dtype |
|---|---:|---|
| `endpose/left_endpose` | `[1048, 7]` | `float64` |
| `endpose/left_gripper` | `[1048]` | `float64` |
| `endpose/right_endpose` | `[1048, 7]` | `float64` |
| `endpose/right_gripper` | `[1048]` | `float64` |
| `pointcloud` | `[1048, 1024, 6]` | `float32` |

## Split 结果

基于本地重采集 55 条 HDF5，已按上游 README 预期整理为 `50 train / 5 test`：

- train：`episode0.hdf5` 到 `episode49.hdf5`
- test：`episode50.hdf5` 到 `episode54.hdf5`

split 通过相对 symlink 创建，原始 HDF5 仍保留在平铺目录，未复制大文件：

- `data/train/episode*.hdf5` -> `../episode*.hdf5`
- `data/test/episode*.hdf5` -> `../episode*.hdf5`

`repro/chronos_rmb/outputs/` 是本地生成物区域，不提交 Git。

## 关于最终 scene_info 报错

用户完整重采集结尾出现：

```text
ERROR: Scene info file '/home/fly/文档/LvChen_workspace/Chronos/RMBench/description/utils/../..//home/sutai/data//cover_blocks/demo_clean/scene_info.json' not found.
```

只读检查确认该报错来自官方采集完成后的附加描述生成步骤：`RMBench/script/collect_data.py` 最后调用 `cd description && bash gen_episode_instructions.sh ...`，而 `RMBench/description/utils/generate_episode_instructions.py` 会重新读取官方 `RMBench/task_config/demo_clean.yml` 中的旧 `save_path: /home/sutai/data/`。它没有使用本地 wrapper 的 overlay 输出路径。

本地重采集输出目录中实际存在 `scene_info.json` 和 `language_annotation.json`，且 55 个 HDF5/video 已写出并通过 Dataset/collate/scaler 验证。因此该报错不阻断当前 Phase 2 数据闭环；它只影响官方附加 instruction JSON 生成，不影响 Chronos 训练烟测所需 HDF5 点云数据。

## 复现命令

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/prepare_phase2_data.py --data-root repro/chronos_rmb/outputs/recollected_data --train-count 50 --test-count 5 --num-workers 0
```

## 结论

`P2-T6` 和 `P2-T7` 所需的数据侧条件已满足：本地已产出 55 个 `cover_blocks demo_clean` episode，形成 `50 train / 5 test` split，点云为官方 collate 可消费的 `[L, 1024, 6]`。

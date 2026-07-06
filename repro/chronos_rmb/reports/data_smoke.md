# Phase 2 Dataset 和 Scaler Smoke

检查日期：2026-07-06

## 目标

- `P2-T2`：检查官方 `PointCloudTrajectoryDataset` 读取字段和 shape。
- `P2-T3`：生成或定位 `cover_blocks demo_clean` 训练所需 scaler。

## 使用命令

完整 Phase 2 准备和 smoke：

```bash
cd /home/cuhk/Documents/LvChen/Chronos
conda run -n Chronos env PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 python repro/chronos_rmb/scripts/prepare_phase2_data.py
```

脚本：

```text
repro/chronos_rmb/scripts/prepare_phase2_data.py
```

## 环境说明

本次 Dataset/scaler smoke 最终使用 `Chronos` conda 环境完成。初始导入官方 Dataset 时缺少 `scipy`：

```text
ModuleNotFoundError: No module named 'scipy'
```

已在 `Chronos` 环境安装并验证：

- `scipy==1.15.3`
- `opencv-python-headless==5.0.0.93`

验证命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -m pip check
```

结果：

```text
No broken requirements found.
```

## Dataset 读取结果

官方 Dataset 能找到 split 后的 HDF5：

```text
[train] Found 40 trajectories for 3D EE processing.
[test] Found 10 trajectories for 3D EE processing.
```

首个 train item shape：

| 输出 | shape | dtype | finite |
|---|---:|---|---|
| `obs` | `[1005, 16]` | `float32` | true |
| `actions` | `[1005, 16, 16]` | `float32` | true |
| `point_cloud` | `[1005, 0]` | `float32` | true |
| `mask` | `[1005]` | `bool` | true |

官方 `parallel_collate_fn_3d` 尚不能通过：

```text
ValueError: not enough values to unpack (expected 2, got 1)
```

原因是当前本地 HDF5 的 `pointcloud` 为 `[L, 0]`，Dataset 输出二维 `[L, 0]`；官方 collate 期待 `point_cloud.shape[1:]` 能解包为 `(N, pc_dim)`，即输入应类似 `[L, N, 6]`。

全量点云检查结果：

```json
{
  "empty_pointcloud_files": 50
}
```

补充核对：

- 当前 `RMBench/task_config/demo_clean.yml` 写有 `episode_num: 55`、`depth: true`、`pointcloud: true`。
- 当前官方 Hugging Face dataset 的 `data/cover_blocks/demo_clean/data` 路径只公开 `episode0.hdf5` 到 `episode49.hdf5` 共 50 个 HDF5；直接请求 `episode50.hdf5` 返回 404。
- 抽查 `episode0.hdf5` 没有 depth dataset，`pointcloud` 为 `[1005, 0]`。这说明当前公开 HDF5 与当前仓库配置/README 对 3D 点云数据的预期不完全一致。

## Scaler 结果

scaler 由官方 `PointCloudTrajectoryDataset.fit_scaler()` 在 train split 上生成。该 scaler 只依赖 16 维 EE obs/action 字段，不依赖点云字段。

| 项 | 值 |
|---|---|
| scaler 路径 | `/home/cuhk/Documents/LvChen/Chronos/repro/chronos_rmb/outputs/scalers/scaler_cover_blocks_ee_3d.pth` |
| 文件大小 | `22238` bytes |
| mean key 数 | `32` |
| std key 数 | `32` |
| `torch.load` in `Chronos` env | 通过，state dict key 数 `64` |

可由后续 wrapper/config 引用的路径记录在：

```text
repro/chronos_rmb/configs/phase2_data_paths.env
```

## 结论

- `P2-T2` 已完成到验收要求：Dataset 找到 train/test HDF5，并输出了 `obs/actions/point_cloud/mask` shape；同时明确记录了当前 HDF5 与官方 3D collate 的 schema 差异。
- `P2-T3` 已完成：`scaler_cover_blocks_ee_3d.pth` 已在 `Chronos` 环境中生成到 overlay output，并通过加载检查。

## 后续风险

- Phase 3 不能直接假设训练 batch 已可用；必须先处理当前数据 `pointcloud=[L,0]` 与官方训练期望 `[L,N,6]` 的差异。
- 如果坚持不改官方算法，下一步应优先确认能否获取带 `[L,1024,6]` 点云的官方/重采集数据；否则只能做明确标注的本地 overlay 兼容实验，不能当作 3D point-cloud Chronos 正式复现证据。

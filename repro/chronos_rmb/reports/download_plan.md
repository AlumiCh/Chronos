# Chronos RMBench 下载入口和本地路径计划

检查日期：2026-07-06

## 目标

对应 `phase_plan.md` 的 `P1-T2`：确认官方下载入口和本地目标路径。

本文件只记录入口和路径计划，不执行 assets/data 下载。`P1-T3`、`P1-T4` 才负责实际下载或定位。

## 当前路径变量

| 变量 | 当前值 / 计划值 | 来源 |
|---|---|---|
| `CHRONOS_REPO_ROOT` | `/home/cuhk/Documents/LvChen/Chronos` | 当前仓库根目录 |
| `RMBENCH_ROOT` | `/home/cuhk/Documents/LvChen/Chronos/RMBench` | `CURRENT_DECISIONS.md` 默认路径策略 |
| `CHRONOS_REPRO_ROOT` | `/home/cuhk/Documents/LvChen/Chronos/repro/chronos_rmb` | `CURRENT_DECISIONS.md` 默认路径策略 |
| `CHRONOS_OUTPUT_ROOT` | `/home/cuhk/Documents/LvChen/Chronos/repro/chronos_rmb/outputs` | overlay 输出根目录，已由 `repro/chronos_rmb/.gitignore` 忽略 |
| `CHRONOS_DATA_ROOT` | 下载后再确认 | 不能凭 README 推断，需在 `P1-T4` 用实际 HDF5 位置确认 |

建议 shell 初始化：

```bash
export CHRONOS_REPO_ROOT=/home/cuhk/Documents/LvChen/Chronos
export RMBENCH_ROOT=$CHRONOS_REPO_ROOT/RMBench
export CHRONOS_REPRO_ROOT=$CHRONOS_REPO_ROOT/repro/chronos_rmb
export CHRONOS_OUTPUT_ROOT=$CHRONOS_REPRO_ROOT/outputs
```

`CHRONOS_DATA_ROOT` 在 `P1-T4` 完成后再设置为实际含 `cover_blocks/demo_clean` HDF5 split 的目录。

## 官方下载入口

### RMBench assets

官方 README 入口：

```bash
cd RMBench
bash script/_download_assets.sh
```

脚本链路：

```bash
cd assets
python _download.py
cd ..
python ./script/update_embodiment_config_path.py
```

`RMBench/assets/_download.py` 使用：

- Hugging Face dataset：`TianxingChen/RMBench`
- `repo_type="dataset"`
- `allow_patterns=["embodiments/**", "objects/**"]`
- `local_dir="."`

计划目标根目录：

```text
/home/cuhk/Documents/LvChen/Chronos/RMBench/assets
```

后续 `P1-T3` 验证重点：

- `RMBench/assets/embodiments/**`
- `RMBench/assets/objects/**`
- eval 需要的 `aloha-agilex` 等 embodiment/object assets 是否可找到

### RMBench demo_clean data

官方 README 入口：

```bash
cd RMBench
bash script/_download_data.sh
```

脚本链路：

```bash
cd data
python _download.py
cd ..
```

`RMBench/data/_download.py` 使用：

- Hugging Face dataset：`TianxingChen/RMBench`
- `repo_type="dataset"`
- `allow_patterns=["data/*/demo_clean/**"]`
- `local_dir="."`

计划目标根目录：

```text
/home/cuhk/Documents/LvChen/Chronos/RMBench/data
```

注意：下载脚本在 `RMBench/data` 内运行，但 Hugging Face pattern 包含 `data/*/demo_clean/**` 前缀；实际落盘后需在 `P1-T4` 用文件系统验证具体路径，不能提前假定一定是 `RMBench/data/cover_blocks/demo_clean` 或 `RMBench/data/data/cover_blocks/demo_clean`。

后续 `P1-T4` 验证重点：

- `cover_blocks/demo_clean/train/*.hdf5`
- `cover_blocks/demo_clean/test/*.hdf5`
- 若下载结果未预先 split，则按官方 README 的 50 train / 5 test 结构整理，并记录实际文件数。

## 输出路径

训练、eval、checkpoint、日志和中间产物计划写入：

```text
/home/cuhk/Documents/LvChen/Chronos/repro/chronos_rmb/outputs
```

ignore 状态已检查：

```text
repro/chronos_rmb/.gitignore: /outputs/
.git/info/exclude: /RMBench/data/**
.git/info/exclude: /RMBench/assets/**
```

## 当前状态

- assets/data 下载入口已从官方 README 和脚本静态确认。
- 本地目标根目录和 env var 来源已明确。
- 未下载 assets。
- 未下载或定位 `cover_blocks demo_clean` HDF5。
- `CHRONOS_DATA_ROOT` 仍等待 `P1-T4` 用实际 HDF5 路径确认。

`P1-T2` 已完成：官方下载入口、assets/data/output 的本地目标路径和 env var 来源已经明确。实际 assets/data 下载仍属于后续 `P1-T3`、`P1-T4`。

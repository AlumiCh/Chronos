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
| `CHRONOS_DATA_ROOT` | `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data` | `P1-T4` 通过实际 HDF5 路径确认 |

建议 shell 初始化：

```bash
export CHRONOS_REPO_ROOT=/home/cuhk/Documents/LvChen/Chronos
export RMBENCH_ROOT=$CHRONOS_REPO_ROOT/RMBench
export CHRONOS_REPRO_ROOT=$CHRONOS_REPO_ROOT/repro/chronos_rmb
export CHRONOS_DATA_ROOT=$RMBENCH_ROOT/data/data
export CHRONOS_OUTPUT_ROOT=$CHRONOS_REPRO_ROOT/outputs
```

`CHRONOS_DATA_ROOT` 已确认指向包含 `cover_blocks/demo_clean` 的下载根目录。当前数据落盘路径为：

```text
$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/episode*.hdf5
```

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

`P1-T3` 验证结果：

- `RMBench/assets/embodiments/aloha-agilex/` 存在，文件数 84。
- `RMBench/assets/objects/003_cover/` 存在，文件数 3。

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

`P1-T4` 验证结果：

- `RMBench/data/data/cover_blocks/demo_clean/data/*.hdf5` 存在，文件数 50。
- 当前下载结果没有 `train/` / `test/` split；split 整理属于 Phase 2 的 `P2-T1`。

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
- assets 已下载并定位到 `RMBench/assets/embodiments/aloha-agilex/` 和 `RMBench/assets/objects/003_cover/`。
- `cover_blocks demo_clean` HDF5 已下载并定位到 `RMBench/data/data/cover_blocks/demo_clean/data/`。
- `CHRONOS_DATA_ROOT=/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data` 已确认。

`P1-T2`、`P1-T3`、`P1-T4` 已完成。Phase 2 仍需整理 `train/` / `test/` split 并验证 Dataset 读取。

# Chronos RMBench 本地复现 Overlay

本目录是本地复现工作的可写区域。官方 `RMBench/` 代码和配置原件默认只读；需要修改路径、训练轮数、评估 episode 数或 checkpoint 位置时，在本目录维护配置副本和 wrapper。

## 目录约定

| 路径 | 用途 | 是否提交 |
|---|---|---|
| `configs/` | 本地配置副本，例如 `deploy_policy.local.yml` | 是，小文件 |
| `scripts/` | 路径参数化 wrapper、训练/评估烟测脚本 | 是 |
| `reports/` | 环境检查、数据 manifest、训练/评估记录、汇报材料 | 是，小文件 |
| `outputs/` | checkpoint、logs、eval 输出、大文件 | 否 |

## 默认变量

```bash
export CHRONOS_REPO_ROOT=/home/cuhk/Documents/LvChen/Chronos
export RMBENCH_ROOT=$CHRONOS_REPO_ROOT/RMBench
export CHRONOS_REPRO_ROOT=$CHRONOS_REPO_ROOT/repro/chronos_rmb
export CHRONOS_DATA_ROOT=<下载后的 RMBench 数据根目录>
export CHRONOS_OUTPUT_ROOT=$CHRONOS_REPRO_ROOT/outputs
```

`CHRONOS_DATA_ROOT` 必须在下载数据后根据实际 `*.hdf5` 位置确认。

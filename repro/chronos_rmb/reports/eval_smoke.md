# Phase 4 Chronos RMBench eval smoke report

检查日期：2026-07-07

## 当前状态

- `P4-T1` 已准备：本地 deploy 配置、任务配置副本和 eval wrapper 已放在 overlay 区域。
- `P4-T2` 已执行：`cover_blocks` 1 episode eval smoke 可启动、完成控制循环并写出 `_result.txt`。
- `P4-T3` 已完成：本文件记录命令、环境、checkpoint、episode 数、输出路径和结论。

## 输入和配置

| 项 | 值 |
|---|---|
| eval wrapper | `repro/chronos_rmb/scripts/eval_smoke.py` |
| deploy 配置 | `repro/chronos_rmb/configs/deploy_policy.local.yml` |
| eval 任务配置副本 | `repro/chronos_rmb/configs/eval_task_config.local.yml` |
| 数据路径环境 | `repro/chronos_rmb/configs/phase2_data_paths.env` |
| checkpoint | `${CHRONOS_OUTPUT_ROOT}/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt` |
| scaler | `${CHRONOS_SCALER_PATH}` |
| task_name | `cover_blocks` |
| task_config label | `demo_clean_eval_smoke` |
| episodes | `1` |
| eval output root | `${CHRONOS_OUTPUT_ROOT}/phase4_eval_smoke` |
| ray tracing denoiser | `none` |
| pointcloud sampler | `stride` |
| eval video | `false` |

## 可直接执行的 eval 命令

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
source repro/chronos_rmb/configs/phase2_data_paths.env
mkdir -p "$CHRONOS_OUTPUT_ROOT/phase4_eval_smoke/terminal_logs"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos \
  python repro/chronos_rmb/scripts/eval_smoke.py \
  --config repro/chronos_rmb/configs/deploy_policy.local.yml \
  --run \
  --episodes 1 \
  2>&1 | tee "$CHRONOS_OUTPUT_ROOT/phase4_eval_smoke/terminal_logs/eval_smoke_$(date +%Y%m%d_%H%M%S).log"
```

## Eval 结果

用户运行结果：

| 项 | 值 |
|---|---|
| terminal log | `repro/chronos_rmb/outputs/phase4_eval_smoke/terminal_logs/eval_smoke_20260707_204614.log` |
| save_dir | `repro/chronos_rmb/outputs/phase4_eval_smoke/eval_result/cover_blocks/Chronos/demo_clean_eval_smoke/phase3_train_smoke_last/20260707_204617` |
| result file | `repro/chronos_rmb/outputs/phase4_eval_smoke/eval_result/cover_blocks/Chronos/demo_clean_eval_smoke/phase3_train_smoke_last/20260707_204617/_result.txt` |
| episode count | `1` |
| seed | `4300000` |
| result | `Fail` |
| success rate | `0.0` |
| reward | `0.0` |

本会话复跑验证结果：

| 项 | 值 |
|---|---|
| terminal log | `repro/chronos_rmb/outputs/phase4_eval_smoke/terminal_logs/eval_smoke_20260707_210216.log` |
| save_dir | `repro/chronos_rmb/outputs/phase4_eval_smoke/eval_result/cover_blocks/Chronos/demo_clean_eval_smoke/phase3_train_smoke_last/20260707_210218` |
| result file | `repro/chronos_rmb/outputs/phase4_eval_smoke/eval_result/cover_blocks/Chronos/demo_clean_eval_smoke/phase3_train_smoke_last/20260707_210218/_result.txt` |
| episode count | `1` |
| seed | `4300000` |
| result | `Fail` |
| success rate | `0.0` |
| reward | `0.0` |

关键输出：

```text
[MambaController] Weights loaded.
Task Name: cover_blocks
Policy Name: Chronos
step: 1500 / 1500
Fail! | max reward: 0
Success rate: 0/1 => 0.0%, current seed: 4300000
Data has been saved to .../20260707_210218/_result.txt
```

`_result.txt` 内容：

```text
Timestamp: 20260707_210218
Instruction Type: unseen
Success Rate: 0.0
Reward: 0.0
```

运行中出现的 Curobo/PyTorch sparse invariant warnings 未导致 eval 失败；terminal log 未出现 `Traceback`、`RuntimeError`、`ModuleNotFoundError` 或 `ERROR`。

## 静态检查记录

已执行 dry-run；该命令只做路径和运行时模块检查，未启动 eval：

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/eval_smoke.py \
  --config repro/chronos_rmb/configs/deploy_policy.local.yml
```

dry-run 结果：

```text
mode=dry-run
task_name=cover_blocks
task_config=demo_clean_eval_smoke
episodes=1
seed=42
gpu_id=0
ckpt_path=/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt
scaler_path=/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/scalers/scaler_cover_blocks_ee_3d.pth
task_config_path=/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/configs/eval_task_config.local.yml
output_root=/home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/phase4_eval_smoke
runtime_modules=curobo, cv2, mplib, open3d, sapien, torch
ray_tracing_denoiser=none
pointcloud_sampler=stride
use_asset_overlay=true
dry_run=no eval started
```

已执行 import-only 预检；该命令按 wrapper 的实际行为先切到 `RMBench`，只验证官方 eval 模块和 Chronos policy 包可导入，未加载 checkpoint、未启动仿真：

```text
eval_module=script.eval_policy
configs_path=/home/fly/文档/LvChen_workspace/Chronos/RMBench/task_config/
policy_module=Chronos
eval_import_preflight_ok
```

## 已修复的首次运行失败

用户首次执行 eval 命令后，checkpoint 反序列化在模型加载阶段失败，尚未进入仿真 eval：

```text
ModuleNotFoundError: No module named 'scaler_M'
```

原因：`last.ckpt` 中保存了顶层模块名 `scaler_M`；wrapper 原先只暴露了 `RMBench/policy` 用于导入 `Chronos` 包，没有同时暴露 `RMBench/policy/Chronos` 这个官方 policy 文件目录。已在 `repro/chronos_rmb/scripts/eval_smoke.py` 的 `add_rmbench_paths()` 中加入该目录，保持官方 `RMBench/**` 不变。

修复后已执行模型加载预检；该命令加载 scaler 和 `last.ckpt`，但不进入仿真 eval：

```text
[MambaController] Loading 3D EE scaler from /home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/scalers/scaler_cover_blocks_ee_3d.pth
[MambaController] Loading weights from /home/fly/文档/LvChen_workspace/Chronos/repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt
[MambaController] Weights loaded.
model_type=MambaController
model_load_preflight_ok
```

## 未验证

- 未进行长训练、完整 benchmark 或论文级 100-trial eval。
- 未证明当前 1 epoch / 1 batch smoke checkpoint 具备任务成功能力；本次 `0/1` 结果符合“工程链路 smoke”，不能作为论文数值复现。
- 未对 `cover_blocks` 失败轨迹做动作质量、感知输入或控制策略层面的细诊断；Phase 4 目标只要求 eval 闭环和可诊断结果。

## 结论

- `P4-T2` 满足：eval 可启动，模型、scaler、checkpoint、RMBench 仿真、policy 推理和 `_result.txt` 写出链路闭环。
- `P4-T3` 满足：命令、环境、checkpoint、episode 数、输出路径、首次失败修复、最终结果和剩余未验证项已记录。
- 本次 smoke 成功率为 `0/1`，只说明短训练 smoke checkpoint 未完成任务，不代表 Chronos/RMBench 论文结果复现失败。

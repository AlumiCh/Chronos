# Phase 3 Chronos 短训练烟测报告

检查日期：2026-07-07

## 目标

- `P3-T2`：通过 overlay 跑 1 epoch / 小 batch 训练烟测，确认训练入口、loss 和 checkpoint 保存链路。
- `P3-T3`：验证本地 checkpoint 可加载，并明确 checkpoint 路径、模型加载入口和关键配置来源。

## 输入和配置

| 项 | 值 |
|---|---|
| 训练 wrapper | `repro/chronos_rmb/scripts/train_smoke.py` |
| 训练配置 | `repro/chronos_rmb/configs/train_smoke.local.yml` |
| 数据路径环境 | `repro/chronos_rmb/configs/phase2_data_paths.env` |
| train split | `${CHRONOS_COVER_BLOCKS_TRAIN_DIR}` |
| test split | `${CHRONOS_COVER_BLOCKS_TEST_DIR}` |
| scaler | `${CHRONOS_SCALER_PATH}` |
| max epochs | `1` |
| batch size | `1` |
| train batches | `1` |
| val batches | `1` |
| max train trajectories | `2` |
| max val trajectories | `1` |
| max frames per trajectory | `32` |

## 训练命令

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
source repro/chronos_rmb/configs/phase2_data_paths.env
mkdir -p "$CHRONOS_OUTPUT_ROOT/phase3_train_smoke/terminal_logs"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos \
  python repro/chronos_rmb/scripts/train_smoke.py \
  --config repro/chronos_rmb/configs/train_smoke.local.yml \
  --run \
  2>&1 | tee "$CHRONOS_OUTPUT_ROOT/phase3_train_smoke/terminal_logs/train_smoke_$(date +%Y%m%d_%H%M%S).log"
```

## 训练输出

| 项 | 值 |
|---|---|
| 成功运行日志 | `repro/chronos_rmb/outputs/phase3_train_smoke/terminal_logs/train_smoke_20260707_193447.log` |
| TensorBoard event | `repro/chronos_rmb/outputs/phase3_train_smoke/logs/cover_blocks/version_1/events.out.tfevents.1783424090.FLY.441532.0` |
| last checkpoint | `repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt` |
| best checkpoint | `repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/mamba-smoke-epoch=00-val_epoch_loss=0.9722.ckpt` |
| `last.ckpt` 大小 | `3807934862` bytes |
| best checkpoint 大小 | `3807934734` bytes |

关键日志：

```text
train_loss=1.610
val_loss=0.972
val_epoch_loss=0.972
`Trainer.fit` stopped: `max_epochs=1` reached.
```

训练日志中未出现 `Traceback`、`RuntimeError` 或 `ERROR`。第一次启动时出现的 CPU/CUDA scaler 共享问题已在 `repro/chronos_rmb/reports/train_smoke_handoff.md` 记录，并通过 `train_smoke.py` 中的模型 scaler `deepcopy` 修正。

## Checkpoint 加载验证

验证命令：

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python - <<'PY'
from pathlib import Path
import torch
from repro.chronos_rmb.scripts import train_smoke

root = Path.cwd()
train_smoke.set_default_env(root)
train_smoke.add_policy_path(root)
config = train_smoke.load_config(root / 'repro/chronos_rmb/configs/train_smoke.local.yml')
_, _, scaler, _ = train_smoke.build_datasets(config, root)
model = train_smoke.build_model(config, scaler)
ckpt_path = root / 'repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt'
ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=False)
missing, unexpected = model.load_state_dict(ckpt['state_dict'], strict=False)
print(f'checkpoint_exists={ckpt_path.exists()}')
print(f'checkpoint_size={ckpt_path.stat().st_size}')
print(f'state_dict_len={len(ckpt["state_dict"])}')
print(f'load_strict_false_missing={len(missing)}')
print(f'load_strict_false_unexpected={len(unexpected)}')
print(f'epoch={ckpt.get("epoch")} global_step={ckpt.get("global_step")}')
print('checkpoint_load_ok')
PY
```

验证结果：

```text
checkpoint_exists=True
checkpoint_size=3807934862
state_dict_len=360
load_strict_false_missing=0
load_strict_false_unexpected=0
epoch=0 global_step=1
checkpoint_load_ok
```

模型加载入口为 `repro/chronos_rmb/scripts/train_smoke.py` 中的 `build_model(config, scaler)`，它复用官方 `RMBench/policy/Chronos/train_par_3D_IMLE_EE.py` 的 `LitMambaParallel`，并通过 overlay 配置设置 `MambaConfig` 的 `embed_dim`、`d_model`、`action_dim`、`lowdim_dim`、`num_blocks` 和 `future_steps`。

## 结论

- `P3-T2` 已满足：1 epoch / 小 batch 训练完成，日志包含 `train_loss`、`val_loss` 和 `val_epoch_loss`，并生成 `last.ckpt`。
- `P3-T3` 已满足：`last.ckpt` 可加载到 wrapper 构建的模型，`missing=0`、`unexpected=0`，checkpoint 记录 `epoch=0`、`global_step=1`。
- 本 smoke 只证明训练入口、loss、checkpoint 保存和加载链路可闭环，不代表论文数值复现。

## 未验证

- 尚未进行 RMBench eval；下一步进入 Phase 4。
- 未进行长训练、完整 benchmark 或论文表格复现。

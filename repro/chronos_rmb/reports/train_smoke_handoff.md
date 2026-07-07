# Phase 3 训练烟测运行前交接

日期：2026-07-07

## 当前状态

本文件只记录 Phase 3 训练烟测运行前准备。训练尚未由 Agent 启动；`P3-T2` 和 `P3-T3` 仍需基于实际训练日志、loss 和 checkpoint 证据验收。

## 运行前检查结果

已在 `Chronos` conda 环境中完成：

- `repro/chronos_rmb/scripts/train_smoke.py` 通过 `py_compile`。
- dry-run 成功：加载本地 scaler，发现 `50 train / 5 test`，裁剪后首个 batch 点云为 `[1, 32, 1024, 6]`，未启动训练。
- 官方训练模块 import 成功：`LitMambaParallel`、`WarmupEMACallback`、`MambaConfig`。
- 当前 CUDA 对 PyTorch 可见：`torch.cuda.is_available() == True`。

训练入口缺失依赖已补齐：

```bash
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python -m pip install pytorch-lightning tensorboard
```

安装后版本：

```text
pytorch-lightning==2.6.5
tensorboard==2.21.0
torch==2.11.0+cu128
mamba-ssm==2.3.2.post1
causal-conv1d==1.6.2.post1
```

残余未验证风险：`pip check` 仍报告当前 `mamba-ssm 2.3.2.post1` 声明依赖 `apache-tvm-ffi`、`quack-kernels`、`tilelang` 未安装；当前只验证到 import 层，训练 forward/backward 是否会触发这些依赖，需由实际训练烟测确认。

## 首次训练启动失败和修正

用户首次启动训练时，Lightning sanity check 在 val dataloader 取样阶段失败：

```text
RuntimeError: Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cpu!
```

定位：wrapper 曾把同一个 `Scaler` 实例同时传给 Dataset 和模型。由于 `Scaler` 是 `torch.nn.Module`，Lightning 会随模型把它移动到 `cuda:0`；Dataset 仍在 CPU 取样，官方 Dataset 调用 `scaler.normalize()` 时出现 CPU 数据与 CUDA mean/std 混用。

修正：`repro/chronos_rmb/scripts/train_smoke.py` 保持 Dataset 使用 CPU scaler，并在构建模型时传入 `copy.deepcopy(scaler)`。dry-run 已增加 device isolation 检查，确认 Dataset scaler 留在 CPU，模型 scaler copy 可独立移动到 CUDA。

## 准备产物

| 项 | 路径 | 说明 |
|---|---|---|
| 训练 wrapper | `repro/chronos_rmb/scripts/train_smoke.py` | 复用官方 Chronos Dataset、collate、MambaConfig、LightningModule 和 EMA callback；不修改官方训练脚本 |
| 训练配置 | `repro/chronos_rmb/configs/train_smoke.local.yml` | 控制 train/test/scaler/checkpoint/log 路径和 1 epoch smoke 参数 |
| 数据路径环境 | `repro/chronos_rmb/configs/phase2_data_paths.env` | Phase 2 已验证的本地重采集 split 和 scaler 路径 |

## 输入

| 项 | 值 |
|---|---|
| train split | `${CHRONOS_COVER_BLOCKS_TRAIN_DIR}` |
| test split | `${CHRONOS_COVER_BLOCKS_TEST_DIR}` |
| scaler | `${CHRONOS_SCALER_PATH}` |
| 默认 max train trajectories | `2` |
| 默认 max val trajectories | `1` |
| 默认 max frames per trajectory | `32` |
| 默认 batch size | `1` |
| 默认 epoch | `1` |
| 默认 train batches | `1` |
| 默认 val batches | `1` |

## 输出

| 项 | 路径 |
|---|---|
| checkpoint | `${CHRONOS_OUTPUT_ROOT}/phase3_train_smoke/checkpoints/cover_blocks/EE_16` |
| TensorBoard logs | `${CHRONOS_OUTPUT_ROOT}/phase3_train_smoke/logs` |
| 建议终端日志 | `${CHRONOS_OUTPUT_ROOT}/phase3_train_smoke/terminal_logs` |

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

## 运行后需要回传/检查的证据

- 终端日志路径。
- 是否打印 `train_loss`、`val_loss` 或 `val_epoch_loss`。
- 是否生成 `${CHRONOS_OUTPUT_ROOT}/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt`。
- 若失败，保留首次异常栈和失败前最后 50 行日志。

## 当前未验证

- 训练 forward/backward 未运行。
- checkpoint 可加载性未验证。
- eval 配置尚未进入 Phase 4。

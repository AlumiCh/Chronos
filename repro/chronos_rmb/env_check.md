# Chronos RMBench 环境检查

检查日期：2026-07-06

## 目标

对应 `phase_plan.md` 的 `P1-T1`：建立 Chronos 环境并验证 CUDA/Mamba。

验收标准：

- `torch.cuda.is_available()` 为 true。
- `mamba_ssm` 可导入。
- `causal_conv1d` 可导入。

## 环境路径

| 项 | 值 |
|---|---|
| 仓库根目录 | `/home/cuhk/Documents/LvChen/Chronos` |
| conda 环境 | `Chronos` |
| conda 环境路径 | `/home/cuhk/miniconda3/envs/Chronos` |
| Python | `3.10.20` |

## 已真实验证

### GPU / CUDA

命令：

```bash
nvidia-smi
```

结果：

- GPU：`NVIDIA GeForce RTX 3080`
- Driver：`580.159.03`
- NVIDIA-SMI CUDA Version：`13.0`

命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -c "import json, platform, torch; print(json.dumps({'python': platform.python_version(), 'torch_version': torch.__version__, 'torch_cuda_version': torch.version.cuda, 'cuda_available': torch.cuda.is_available(), 'cuda_device_count': torch.cuda.device_count(), 'cuda_device_name': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}, indent=2))"
```

结果：

```json
{
  "python": "3.10.20",
  "torch_version": "2.4.1+cu121",
  "torch_cuda_version": "12.1",
  "cuda_available": true,
  "cuda_device_count": 1,
  "cuda_device_name": "NVIDIA GeForce RTX 3080"
}
```

### `causal_conv1d`

安装命令：

```bash
conda run -n Chronos python -m pip install "causal-conv1d==1.4.0" --no-build-isolation
```

验证命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -c "import causal_conv1d, importlib.metadata; print({'causal_conv1d_import': True, 'version': importlib.metadata.version('causal-conv1d')})"
```

结果：

```text
{'causal_conv1d_import': True, 'version': '1.4.0'}
```

### `mamba_ssm`

安装来源：

- 预编译 wheel：`mamba_ssm-2.2.2+cu122torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl`
- 安装命令：`conda run -n Chronos python -m pip install --no-deps /tmp/mamba_ssm-2.2.2+cu122torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl`
- 后续补齐依赖：`transformers==4.44.2`、`huggingface_hub==0.25.0`、`urllib3`、`certifi`、`tqdm`、`typeguard`

验证命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -c "import mamba_ssm, importlib.metadata; print({'mamba_ssm_import': True, 'version': importlib.metadata.version('mamba-ssm')})"
```

结果：

```text
{'mamba_ssm_import': True, 'version': '2.2.2'}
```

导入时出现非阻塞 warning：

- `torch.cuda.amp.custom_fwd/custom_bwd` deprecation warning。
- Hugging Face cache 目录 `/home/cuhk/.cache/huggingface/hub` 不可写；如后续需要下载模型文件，应设置 `TRANSFORMERS_CACHE` 到可写目录。当前 import 验收不受影响。

### 依赖一致性

命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -m pip check
```

结果：

```text
No broken requirements found.
```

## 问题处理记录

### `mamba_ssm`

初始验证命令：

```bash
conda run -n Chronos python -c "import mamba_ssm, importlib.metadata; print({'mamba_ssm_import': True, 'version': importlib.metadata.version('mamba-ssm')})"
```

初始结果：

```text
ModuleNotFoundError: No module named 'mamba_ssm'
```

验证命令：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -c "import mamba_ssm, importlib.metadata; print({'mamba_ssm_import': True, 'version': importlib.metadata.version('mamba-ssm')})"
```

结果：

```text
{'mamba_ssm_import': True, 'version': '2.2.2'}
```

已尝试命令：

```bash
conda run -n Chronos python -m pip install mamba-ssm --no-build-isolation
conda run -n Chronos python -m pip install "mamba-ssm==2.2.2" --no-build-isolation
timeout 90s conda run --no-capture-output -n Chronos python -m pip install "mamba-ssm==2.2.2" --no-build-isolation -v
curl -fL --retry 5 --retry-all-errors --connect-timeout 20 -o /tmp/mamba_ssm-2.2.2+cu122torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl https://github.com/state-spaces/mamba/releases/download/v2.2.2/mamba_ssm-2.2.2+cu122torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
```

观察：

- 默认 `mamba-ssm` 安装在本会话中长时间无输出，已人工中止。
- `mamba-ssm==2.2.2` 进入源码 wheel 构建，90 秒内未完成，被 `timeout` 终止。
- 用户本地完整运行 `conda run --no-capture-output -n Chronos python -m pip install "mamba-ssm==2.2.2" --no-build-isolation -v` 后，pip 猜出 wheel URL：`https://github.com/state-spaces/mamba/releases/download/v2.2.2/mamba_ssm-2.2.2+cu122torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl`，但 Python urllib 下载时报 `SSL: UNEXPECTED_EOF_WHILE_READING`，导致 wheel build 失败。
- 直接尝试 `v2.2.2` 的常见 torch 2.4 / cu12 wheel URL，`cxx11abiFALSE` 和 `cxx11abiTRUE` 两个变体均返回 404。
- 用 `curl` 访问 pip 猜出的 `cu122torch2.4` wheel URL 时，服务器返回约 `308M` 文件并开始下载，说明该 URL 存在；当前会话下载速度约几十 KB/s，预计耗时超过一小时，已中止以避免长时间轮询。
- GitHub release 页面可见 `v2.2.2` 存在并显示 `Assets 86`，但 GitHub API 被公网 IP rate limit，未能列出实际 asset 名称。
- 用户用断点续传方式下载 wheel 后，`mamba-ssm==2.2.2` 安装成功。
- 因为 wheel 使用 `--no-deps` 安装，首次 import 又缺 `transformers`；补齐 `transformers==4.44.2` 后，在 `PYTHONNOUSERSITE=1` 下继续暴露出 `urllib3`、`certifi`、`tqdm` 缺失。将这些依赖安装进 conda env 后，`mamba_ssm` 导入通过。

当前状态：`P1-T1` 已达到验收标准。

## 当前结论

`P1-T1` 已完成：`torch.cuda.is_available()`、`causal_conv1d`、`mamba_ssm` 均在 `Chronos` 环境中真实验证通过。

## Phase 3 训练入口依赖补充

补充日期：2026-07-07

当前机器的可访问仓库根目录为：

```text
/home/fly/文档/LvChen_workspace/Chronos
```

为运行官方 `RMBench/policy/Chronos/train_par_3D_IMLE_EE.py` 中的 Lightning 训练入口，已补充：

```bash
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python -m pip install pytorch-lightning tensorboard
```

安装后验证：

```bash
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python - <<'PY'
import sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root / 'RMBench' / 'policy' / 'Chronos'))
from train_par_3D_IMLE_EE import LitMambaParallel, WarmupEMACallback
from mamba_policy_par_3D_IMLE import MambaConfig
print('import-ok', LitMambaParallel.__name__, WarmupEMACallback.__name__, MambaConfig.__name__)
PY
```

结果：

```text
import-ok LitMambaParallel WarmupEMACallback MambaConfig
```

当前已验证版本：

```text
pytorch-lightning==2.6.5
tensorboard==2.21.0
torch==2.11.0+cu128
mamba-ssm==2.3.2.post1
causal-conv1d==1.6.2.post1
```

残余风险：

```text
mamba-ssm 2.3.2.post1 requires apache-tvm-ffi, which is not installed.
mamba-ssm 2.3.2.post1 requires quack-kernels, which is not installed.
mamba-ssm 2.3.2.post1 requires tilelang, which is not installed.
```

上述 `pip check` 问题目前只确认存在于包依赖声明层；`mamba_ssm`、`causal_conv1d` 和官方训练模块 import 已通过。训练 forward/backward 是否需要这三个包，需在 Phase 3 训练烟测中确认。

## Phase 2 依赖补充

补充日期：2026-07-06

为在 `Chronos` 环境中直接运行官方 `PointCloudTrajectoryDataset`，已补充：

```bash
conda run -n Chronos python -m pip install scipy
conda run -n Chronos python -m pip install opencv-python-headless
```

安装后验证：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -m pip check
```

结果：

```text
No broken requirements found.
```

当前已验证版本：

```text
scipy==1.15.3
opencv-python-headless==5.0.0.93
```

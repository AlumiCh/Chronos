# Phase 1 T3/T4 Assets 和数据获取状态

检查日期：2026-07-06

## 目标

- `P1-T3`：下载或定位 RMBench assets。
- `P1-T4`：下载或定位 `cover_blocks demo_clean` HDF5 数据。

## 当前本地状态

已检查路径：

```text
/home/cuhk/Documents/LvChen/Chronos/RMBench/assets
/home/cuhk/Documents/LvChen/Chronos/RMBench/data
```

结果：

- `RMBench/assets/embodiments/aloha-agilex/` 存在，文件数 84。
- `RMBench/assets/objects/003_cover/` 存在，文件数 3。
- `RMBench/data/data/cover_blocks/demo_clean/data/*.hdf5` 存在，文件数 50。
- `P1-T3`、`P1-T4` 已完成。

## 官方来源和最小目标

官方下载入口来自：

- `RMBench/assets/_download.py`
- `RMBench/data/_download.py`

最小 smoke 目标：

- assets：`embodiments/aloha-agilex/**`、`objects/003_cover/**`
- data：`data/cover_blocks/demo_clean/**`

说明：

- 未运行 `RMBench/script/_download_assets.sh`，因为该脚本下载后会运行 `script/update_embodiment_config_path.py` 并生成/写入 embodiment `.yml`，不符合本阶段默认只读官方配置的边界。
- 当前只尝试通过 `huggingface_hub.snapshot_download` 下载官方 dataset `TianxingChen/RMBench` 的最小必要路径。

## 已遇到的阻塞

用户在本地运行 assets 最小下载命令时，失败于 Hugging Face API TLS 握手阶段：

```text
requests.exceptions.SSLError:
HTTPSConnectionPool(host='huggingface.co', port=443): Max retries exceeded with url: /api/datasets/TianxingChen/RMBench/revision/main
Caused by SSLError(SSLEOFError(8, '[SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol'))
```

判断：

- 失败发生在访问 Hugging Face API repo metadata 时，还没有进入文件下载。
- 当前没有证据表明 `allow_patterns`、本地路径或 repo id 写错。
- 这是网络/TLS 通道问题，和 P1-T1 环境导入验证无关。
- 用户切换 VPN 节点后使用官方 Hugging Face endpoint 下载成功，没有使用镜像。

## 验收检查

命令：

```bash
cd /home/cuhk/Documents/LvChen/Chronos
find RMBench/assets/embodiments/aloha-agilex RMBench/assets/objects/003_cover RMBench/data -maxdepth 6 \( -type f -o -type d \) | sed -n '1,200p'
find RMBench/data -path '*cover_blocks*demo_clean*' -type f -name '*.hdf5' | sed -n '1,120p'
```

额外抽查：

```bash
conda run -n Chronos env PYTHONNOUSERSITE=1 python -c "import h5py, json; from pathlib import Path; p=Path('RMBench/data/data/cover_blocks/demo_clean/data/episode0.hdf5'); f=h5py.File(p,'r'); out={'path': str(p), 'top_level_keys': list(f.keys())}; print(json.dumps(out, indent=2)); f.close()"
```

HDF5 抽查结果：

```json
{
  "path": "RMBench/data/data/cover_blocks/demo_clean/data/episode0.hdf5",
  "top_level_keys": [
    "endpose",
    "joint_action",
    "observation",
    "pointcloud",
    "third_view_rgb"
  ]
}
```

补充说明：

- 当前下载结果没有 `train/` 或 `test/` 目录。
- `CHRONOS_DATA_ROOT` 应设置为 `/home/cuhk/Documents/LvChen/Chronos/RMBench/data/data`，其下存在 `cover_blocks/demo_clean/data/episode0.hdf5`。
- Phase 2 的 `P2-T1` 需要把 50 个 HDF5 整理为训练/测试 split，或记录当前官方下载包与 README 中 55 条示例说明的差异。

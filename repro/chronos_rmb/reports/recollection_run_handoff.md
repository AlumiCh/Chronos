# Phase 2 P2-T6 重采集运行前交接

检查日期：2026-07-07

## 当前状态

P2-T6 已于 2026-07-07 完成。本文档保留运行前交接、运行期阻断和最终完成证据，便于追踪本地重采集为什么需要 wrapper overlay。

最终产物位于：

```text
repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean
```

当前完整数据进度为 55/55；P2-T7 的 split、Dataset、collate 和 scaler 验证结果见 `repro/chronos_rmb/data_manifest.md` 与 `repro/chronos_rmb/reports/data_smoke.md`。

## 进度输出确认

当前 wrapper 已提供终端进度条：

- `seed/planning`：跟踪 55 条 seed/轨迹规划成功数。
- `hdf5/pointcloud`：跟踪 55 条 HDF5 和 pointcloud 写出数。

wrapper 仍保留官方 `collect_data.py` 的逐 episode 文本日志，例如成功、失败、seed、任务名等信息。

为保证进度实时显示，执行命令使用 `conda run --no-capture-output`。

## 运行前 dry-run

已通过 dry-run 验证：

- `episode_num`: 55
- `pcd_down_sample_num`: 1024
- `pointcloud`: true
- `depth`: true
- 输出根目录：`repro/chronos_rmb/outputs/recollected_data`
- episode 输出目录：`repro/chronos_rmb/outputs/recollected_data/cover_blocks/demo_clean`

## 2026-07-07 首次运行阻断

用户执行真实重采集命令后，P2-T6 仍未进入采集循环：

- 第一次阻断：`ModuleNotFoundError: No module named 'sapien'`。
- 补齐 RMBench 采集侧基础依赖后，第二次阻断：`ModuleNotFoundError: No module named 'curobo'`，随后官方 `RMBench/envs/robot/robot.py` 无法 `from .planner import CuroboPlanner`。

只读检查确认 `RMBench/assets/embodiments/aloha-agilex/config.yml` 当前为 `planner: "curobo"`，且 `RMBench/envs/_base_task.py` 的 `load_robot()` 会调用 `robot.set_planner()`。因此 P2-T6 真实重采集需要先在 `Chronos` conda 环境安装 Curobo；这不是空点云数据本身的问题。

wrapper 已增加运行前依赖预检和 `--preflight`，会在启动采集前明确报告缺失模块，避免长命令进入官方 traceback。

建议先执行：

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py --preflight
```

如果仍缺 `curobo`，按官方 `_install.sh` 的版本来源安装 Curobo v0.7.8，但不要 clone 到只读的 `RMBench/envs/`。可放在仓库外的本地依赖目录后 editable install：

```bash
mkdir -p "$HOME/文档/LvChen_workspace/Chronos_external_deps"
cd "$HOME/文档/LvChen_workspace/Chronos_external_deps"
git clone --branch v0.7.8 --depth 1 https://github.com/NVlabs/curobo.git
cd curobo
PYTHONNOUSERSITE=1 conda run --no-capture-output -n Chronos pip install -e . --no-build-isolation
```

## 2026-07-07 debug 运行结论

用户安装 Curobo 后，`--preflight` 通过，但真实采集先后暴露两个运行期问题：

1. Curobo 子进程读取 `collision_aloha_left.yml` / `collision_aloha_right.yml` 时仍使用旧路径 `/home/ubuntu/Desktop/RoboHorizon/...`。
2. 当前 `warp-lang 1.14.0` 提供的是顶层 `warp.device_from_torch` 等 API，而 Curobo v0.7.8 代码调用 `warp.torch.device_from_torch`。

已在本地 wrapper 中修复，不改官方 `RMBench/**`：

- 默认生成 asset overlay：`repro/chronos_rmb/outputs/asset_overlays/aloha-agilex`，从官方 `*_tmp.yml` 生成当前机器绝对路径。
- 默认启用 runtime shim：`repro/chronos_rmb/runtime_shims/sitecustomize.py`，给当前 `warp-lang` 补充 Curobo 期望的 `warp.torch` 兼容命名空间，并通过 `PYTHONPATH` 传给 multiprocessing 子进程。

验证结果：

- `py_compile` 通过。
- debug 真实采集已越过 Curobo 路径和 Warp API 问题，`seed/planning` 连续成功到 episode 4。
- 已按用户要求中止，不继续跑完整 55 条；当前只留下 `seed.txt` 和 `_traj_data/episode0.pkl` 到 `episode4.pkl`，尚未进入 HDF5/pointcloud 写出阶段。
- 静态检查确认 `missing pytorch3d` 会导致官方 pointcloud FPS fallback 直接 `exit()`；已按官方来源安装 `pytorch3d==0.7.8`，第一次 build isolation 失败后使用 `--no-build-isolation` 成功构建安装。
- `pytorch3d.ops.sample_farthest_points` 导入通过。
- 最终 `--preflight` 通过，并显示 `runtime_shims`、`asset_overlays` 和 `required_runtime_modules` 包含 `pytorch3d`。

后续用户直接运行同一命令会从已有 5 条 seed/pre-motion 缓存续跑，目标仍是补到 55 条并进入 HDF5/pointcloud 阶段。

## 2026-07-07 HDF5/pointcloud 阶段补丁

用户完成 55 条 seed/planning 后进入 HDF5/pointcloud 阶段，终端出现 `svulkan2 OIDN Error: invalid handle`，随后在 `RMBench/envs/camera/camera.py` 的 `pytorch3d.ops.sample_farthest_points(...).cpu().numpy()` 处被人工中断。该 traceback 的最终异常是 `KeyboardInterrupt`，不是 Python 抛出的功能性异常；但它暴露出官方 PyTorch3D FPS 对当前 smoke 重采集过慢，容易卡在 pointcloud 下采样。

已在本地 wrapper 中做两项调整：

- 进度显示从双 `tqdm` 改为单行 `\r` 覆盖式状态行，避免每次更新都新增一行。
- 默认 pointcloud sampler 改为 `stride`，patch `envs.camera.camera.fps`，返回官方 `get_pcd()` 期望的 `(sampled_points, torch_indices[1, K])`。这只影响本地 wrapper 运行，不改官方 `RMBench/envs/camera/camera.py`。

验证结果：

- `py_compile` 通过。
- `--preflight` 通过，并显示 `pointcloud_sampler: stride`、`pointcloud_sampler_info.status: patched`。
- 小输入 sampler 形状测试通过：`sampled.shape == (1024, 3)`，`idx.shape == [1, 1024]`，`points[idx]` 可取回 `(1024, 3)`。

如需回退官方 PyTorch3D FPS，可在命令末尾追加：`--pointcloud-sampler official`。当前 Phase 2 工程闭环默认使用 `stride`，目标是尽快得到非空 `[L, 1024, 6]` 点云并进入 P2-T7 校验。


## 2026-07-07 OIDN/ffmpeg debug 更新

用户反馈原命令在 HDF5/pointcloud 阶段继续刷屏。复跑原命令确认：刷屏来源不是进度条，也不是 stride sampler，而是官方 `RMBench/envs/_base_task.py` 在 `setup_scene()` 中固定启用 `sapien.render.set_ray_tracing_denoiser("oidn")` 后，当前机器的 svulkan2/OIDN 组合持续输出：

```text
[svulkan2] [error] OIDN Error: unsupported device type: CUDA
[svulkan2] [error] OIDN Error: invalid handle
```

已在本地 wrapper 中新增 `--ray-tracing-denoiser`，默认值为 `none`，通过拦截 `sapien.render.set_ray_tracing_denoiser` 避免官方 OIDN 设置生效；不改官方 `RMBench/envs/_base_task.py`。`--preflight` 已验证 `render_overrides.status == patched`。

关闭 OIDN 后，原命令继续前进到 video 写出阶段，并暴露新的明确依赖问题：官方 `RMBench/envs/utils/images_to_video.py` 无条件调用 `subprocess.Popen(["ffmpeg", ...])`，但 `Chronos` 环境 PATH 中没有 `ffmpeg`。环境里已有 `imageio-ffmpeg`，因此 wrapper 已新增 ffmpeg bridge：若 PATH 找不到 `ffmpeg`，就将 `imageio_ffmpeg.get_ffmpeg_exe()` 桥接到 `repro/chronos_rmb/outputs/runtime_bin/ffmpeg` 并 prepend 到当前进程 PATH。

验证结果：

- `py_compile` 通过。
- `--preflight` 通过，并显示 `ray_tracing_denoiser: none`、`render_overrides.status: patched`、`ffmpeg.status: imageio_ffmpeg_bridge`。
- 复跑用户原命令后，没有再出现 `svulkan2 OIDN Error` 刷屏。
- 已成功生成 `data/episode0.hdf5` 和 `video/episode0.mp4`；`episode0.hdf5` 文件大小约 2.6G，`episode0.mp4` 文件大小约 1.6M。
- `episode0.hdf5` 可打开，顶层包含 `pointcloud` dataset，shape 为 `(1048, 1024, 6)`，证明新采集点云不是公开数据中的空 `[L, 0]`。
- 本次 debug 为避免继续长跑，已在 episode1 采样中人工中断，并清理中断产生的临时 `.cache/episode1`；P2-T6 仍未完成，当前完整数据进度为 1/55。

用户下一次执行同一命令会从已有 `episode0.hdf5` 后续跑，目标是补齐 `episode1.hdf5` 到 `episode54.hdf5`。

## 2026-07-07 完整重采集完成

用户完整执行重采集命令后，数据侧产物已补齐：

- `data/episode0.hdf5` 到 `data/episode54.hdf5`：55 个。
- `video/episode0.mp4` 到 `video/episode54.mp4`：55 个。
- `_traj_data/episode0.pkl` 到 `_traj_data/episode54.pkl`：55 个。
- `seed.txt`：55 个 seed。
- `scene_info.json` 和 `language_annotation.json`：均存在于重采集输出目录。

全量 HDF5 元数据检查确认所有 `pointcloud` 均为 `[L, 1024, 6]`，episode 长度范围为 `996` 到 `1073`，schema 异常数为 `0`。后续 `prepare_phase2_data.py --data-root repro/chronos_rmb/outputs/recollected_data --train-count 50 --test-count 5 --num-workers 0` 已通过，生成 `50 train / 5 test` split 并重新生成 scaler。

重采集最后出现的：

```text
ERROR: Scene info file '/home/fly/文档/LvChen_workspace/Chronos/RMBench/description/utils/../..//home/sutai/data//cover_blocks/demo_clean/scene_info.json' not found.
```

只影响官方附加 instruction JSON 生成。只读检查确认原因是 `RMBench/description/utils/generate_episode_instructions.py` 重新读取官方 `RMBench/task_config/demo_clean.yml` 中的旧 `save_path: /home/sutai/data/`，没有使用本地 wrapper 的 overlay 输出路径。该错误不影响 HDF5、video、pointcloud、Dataset、collate 或 scaler 链路，因此不阻断 Phase 2。

## 用户执行命令

在终端执行：

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py --gpu-id 0
```

如需把重采集数据写到外部数据盘，改用：

```bash
cd "/home/fly/文档/LvChen_workspace/Chronos"
PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 conda run --no-capture-output -n Chronos python repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py --gpu-id 0 --save-root /absolute/path/to/recollected_data
```

`--save-root` 是输出根目录，wrapper 会自动追加 `cover_blocks/demo_clean`。

## 执行后交接给 Agent

重采集结束后，把终端最后 80-120 行输出交回，或直接让我检查本地输出目录。下一步应进入 P2-T7：校验 55 个 HDF5、`50 train / 5 test` split、`pointcloud [L,1024,6]`、官方 Dataset/collate 和 scaler。

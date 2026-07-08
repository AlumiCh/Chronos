# Chronos 当前决策

本文档记录当前复现工作的有效主线和工程边界。后续 Agent 应先读本文档，再读 `phase_plan.md` 和 `REPO_MAP.md`。

## 当前有效主线

- 长期目标：聚焦 RMBench 基准下复现 Chronos 论文结果，覆盖 RMBench 全任务数据、Chronos 训练/eval、RMBench baseline 对照、结果表格重建和差距分析；最终汇报后移到 RMBench 基准复现链路之后。
- 近期目标：先把官方当前公开代码下的 `RMBench cover_blocks demo_clean` 从数据、scaler、短训练、少量评估闭环推进到单任务论文级训练和 100-trial eval；完成或明确阻断后，再做剩余 RMBench 任务的数据下载、split/scaler 和复现。
- 工程优先级：已补齐可被官方 3D collate 消费的 55 条本地重采集 `cover_blocks` 数据，并确认训练入口、checkpoint、评估入口可闭环；Phase 5 已建立 RMBench 目标矩阵、资源差距和执行门禁，下一步按 `phase_plan.md` Phase 6 先推进 `cover_blocks` 单任务论文级复现，不立即展开全任务复现。
- 当前仓库公开范围：RMBench 版 Chronos policy、3D point-cloud policy、Mamba 历史编码、IMLE coarse prior、second-order acceleration refinement、RMBench training/eval entrypoints。

## 当前不做

- 不重写 Chronos 算法。
- 不直接修改官方 `RMBench/` 代码和配置原件。
- 不把 smoke 结果当成 RMBench 基准论文数值复现；RMBench 基准结果必须经过 `phase_plan.md` 的 Phase 5 到 Phase 10。
- 不在未经用户逐次明确授权的情况下启动长训练或完整 benchmark。

## 路径和 overlay 策略

官方代码只读，路径通过 env var 或 overlay CLI wrapper 参数化。默认变量：

```bash
export CHRONOS_REPO_ROOT=/home/fly/文档/LvChen_workspace/Chronos
export RMBENCH_ROOT=$CHRONOS_REPO_ROOT/RMBench
export CHRONOS_REPRO_ROOT=$CHRONOS_REPO_ROOT/repro/chronos_rmb
export CHRONOS_DATA_ROOT=$CHRONOS_REPRO_ROOT/outputs/recollected_data
export CHRONOS_OUTPUT_ROOT=$CHRONOS_REPRO_ROOT/outputs
export CHRONOS_SCALER_PATH=$CHRONOS_OUTPUT_ROOT/scalers/scaler_cover_blocks_ee_3d.pth
```

当前机器的实测路径记录在 `repro/chronos_rmb/configs/phase2_data_paths.env`。`CHRONOS_DATA_ROOT` 当前指向本地重采集输出：

- `$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/episode0.hdf5` 到 `episode54.hdf5`
- `$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/train/episode0.hdf5` 到 `episode49.hdf5`
- `$CHRONOS_DATA_ROOT/cover_blocks/demo_clean/data/test/episode50.hdf5` 到 `episode54.hdf5`

注意：上游 `README.md` 示例写的是 55 条演示、`50 train / 5 test`；2026-07-06 通过 Hugging Face API 核对官方 `TianxingChen/RMBench` dataset 的 `data/cover_blocks/demo_clean/data` 路径，当前只公开 `episode0.hdf5` 到 `episode49.hdf5` 共 50 个文件，直接请求 `episode50.hdf5` 返回 404。这是本地重采集路线的历史触发原因，不再作为当前 Phase 3 数据输入。

上述“公开数据只含 50 条且点云为空”的事实保留为历史阻断记录；当前 Phase 3 不再使用这批公开 HDF5 作为训练 smoke 输入。

Phase 2 本地重采集已补齐 55 个 `cover_blocks demo_clean` episode。全量 HDF5 检查确认 `pointcloud` 均为 `[L, 1024, 6]`，官方 Dataset 和 `parallel_collate_fn_3d` 已通过；scaler 已基于重采集 train split 重新生成到 `$CHRONOS_SCALER_PATH`。

## 运行策略

- 训练和评估烟测使用 overlay wrapper。
- Phase 3 训练烟测应使用本地重采集数据 split，不使用公开 50 条空点云 HDF5。
- Phase 3 训练运行前入口为 `repro/chronos_rmb/scripts/train_smoke.py`，最小配置为 `repro/chronos_rmb/configs/train_smoke.local.yml`，运行交接命令记录在 `repro/chronos_rmb/reports/train_smoke_handoff.md`。
- Phase 3 短训练烟测已完成，证据记录在 `repro/chronos_rmb/reports/train_smoke.md`；本地 checkpoint 为 `repro/chronos_rmb/outputs/phase3_train_smoke/checkpoints/cover_blocks/EE_16/last.ckpt`，已用于 Phase 4 少量 eval smoke。
- Phase 4 eval smoke 已完成，入口为 `repro/chronos_rmb/scripts/eval_smoke.py`，配置为 `repro/chronos_rmb/configs/deploy_policy.local.yml`；1 episode `cover_blocks` eval 可启动、跑完 1500 step 并写出 `_result.txt`，结果为 `0/1` success、reward `0.0`，证据记录在 `repro/chronos_rmb/reports/eval_smoke.md`。该结果只证明工程闭环，不代表论文数值复现。
- Phase 5 RMBench 目标矩阵和复现资源审计已完成，交付为 `repro/chronos_rmb/reports/paper_reproduction_scope.md` 和 `repro/chronos_rmb/reports/rmbench_execution_plan.md`；最新路线改为 Phase 6 先做 `cover_blocks` 单任务论文级复现，Phase 7-8 再做剩余任务的数据下载、split/scaler 和复现。最终汇报阶段后移到 Phase 10。
- 本地重采集入口为 `repro/chronos_rmb/scripts/recollect_cover_blocks_demo_clean.py`，配置为 `repro/chronos_rmb/configs/recollect_demo_clean.local.yml`，默认输出根目录为 `repro/chronos_rmb/outputs/recollected_data`。
- 本地重采集 wrapper 默认生成本地 asset overlay 到 `repro/chronos_rmb/outputs/asset_overlays/aloha-agilex`，用于修正 `aloha-agilex` Curobo YAML 中的旧绝对路径；不直接改官方 `RMBench/assets/embodiments/aloha-agilex/*.yml`。
- 本地重采集 wrapper 默认启用 `repro/chronos_rmb/runtime_shims/`，为 Curobo v0.7.8 兼容当前 `warp-lang` 顶层 torch interop API；不改外部 Curobo 源码。
- 本地重采集 wrapper 默认使用 `--pointcloud-sampler stride`，绕开官方 PyTorch3D FPS 在 HDF5/pointcloud 阶段的长时间卡顿；这是工程闭环优先的本地数据下采样策略，可用 `--pointcloud-sampler official` 回退官方 FPS。
- 本地重采集 wrapper 默认使用 `--ray-tracing-denoiser none`，拦截官方 `oidn` denoiser 设置，避免当前机器在 HDF5/pointcloud 渲染阶段出现 `svulkan2 OIDN Error` 刷屏；可用 `--ray-tracing-denoiser official` 回退官方设置。
- 本地重采集 wrapper 若在 PATH 中找不到 `ffmpeg`，会使用已安装的 `imageio-ffmpeg` 在 `repro/chronos_rmb/outputs/runtime_bin/ffmpeg` 生成本地桥接入口，并仅对当前采集进程 prepend PATH；不改官方 `RMBench/envs/utils/images_to_video.py`。
- 不直接改以下官方文件：
  - `RMBench/policy/Chronos/train_par_3D_IMLE_EE.py`
  - `RMBench/policy/Chronos/M_dataset_robotwin3D_E.py`
  - `RMBench/policy/Chronos/deploy_policy.yml`
  - `RMBench/policy/Chronos/deploy_policy.py`
  - `RMBench/task_config/demo_clean.yml`
- 如需修改配置，复制到 `repro/chronos_rmb/configs/` 后修改副本。
- 训练输出、eval 输出、checkpoint、日志、大数据放到 `CHRONOS_OUTPUT_ROOT` 或本地数据目录，不提交 Git。

## Git 和 upstream 最佳实践

- 建议在分支 `repro/chronos-smoke` 上做本地复现治理和 wrapper 工作，保留 `main` 跟踪官方 upstream。
- 每次拉 upstream 前先运行 `git status --short`。
- 本地 docs/overlay 改动先 commit 或 stash，再拉官方更新。
- 生成数据、assets、checkpoint、logs、eval_result 不提交。优先写入本地 `.git/info/exclude`，避免改 upstream `.gitignore`。
- 如果团队需要共享忽略规则，只在 `repro/chronos_rmb/.gitignore` 管 overlay 输出，不改根 `.gitignore`。
- 如果 upstream 后续新增同名维护文档，优先保留 upstream 文件，再把本地内容迁移到 `repro/chronos_rmb/docs/` 或重新合并。

## Agent 默认编辑权限

默认允许编辑：

- `CURRENT_DECISIONS.md`
- `phase_plan.md`
- `REPO_MAP.md`
- `.agents/skills/**`
- `repro/chronos_rmb/**`

默认不允许编辑：

- `README.md`
- `RMBench/policy/Chronos/**`
- `RMBench/script/**`
- `RMBench/task_config/**`
- `RMBench/envs/**`

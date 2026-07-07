#!/usr/bin/env python3
"""Run RMBench cover_blocks/demo_clean recollection from a local overlay config."""

from __future__ import annotations

import argparse
import copy
import importlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


TASK_NAME = "cover_blocks"
TASK_CONFIG = "demo_clean"


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parents[3]


def is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.load(f, Loader=yaml.FullLoader)
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a YAML mapping: {path}")
    return data


def validate_recollection_config(config: dict[str, Any]) -> None:
    errors: list[str] = []
    data_type = config.get("data_type", {})
    camera = config.get("camera", {})

    expected_values: tuple[tuple[str, Any, Any], ...] = (
        ("episode_num", config.get("episode_num"), 55),
        ("collect_data", config.get("collect_data"), True),
        ("pcd_down_sample_num", config.get("pcd_down_sample_num"), 1024),
        ("data_type.depth", data_type.get("depth"), True),
        ("data_type.pointcloud", data_type.get("pointcloud"), True),
        ("data_type.endpose", data_type.get("endpose"), True),
        ("data_type.qpos", data_type.get("qpos"), True),
        ("camera.collect_head_camera", camera.get("collect_head_camera"), True),
    )
    for key, actual, expected in expected_values:
        if actual != expected:
            errors.append(f"{key} must be {expected!r}, got {actual!r}")

    if "save_path" not in config:
        errors.append("save_path is required")

    if errors:
        raise ValueError("Invalid recollection config:\n- " + "\n- ".join(errors))


def resolve_embodiment_path(rmbench_root: Path, robot_file: str) -> Path:
    path = Path(robot_file)
    if path.is_absolute():
        return path.resolve()
    return (rmbench_root / path).resolve()


def get_selected_embodiments(config: dict[str, Any]) -> list[str]:
    embodiment = config.get("embodiment")
    if not isinstance(embodiment, list):
        raise ValueError("embodiment must be a YAML list")
    if len(embodiment) == 1:
        return [str(embodiment[0])]
    if len(embodiment) == 3:
        return [str(embodiment[0]), str(embodiment[1])]
    raise ValueError("embodiment must contain one dual-arm entry or three single-arm entries")


def collect_embodiment_runtime_info(config: dict[str, Any], rmbench_root: Path) -> list[dict[str, str]]:
    registry_path = rmbench_root / "task_config" / "_embodiment_config.yml"
    registry = load_yaml(registry_path)
    runtime_info: list[dict[str, str]] = []

    for name in get_selected_embodiments(config):
        entry = registry.get(name)
        if not isinstance(entry, dict) or not entry.get("file_path"):
            raise ValueError(f"Missing embodiment file path for {name}")
        embodiment_path = resolve_embodiment_path(rmbench_root, str(entry["file_path"]))
        embodiment_config = load_yaml(embodiment_path / "config.yml")
        runtime_info.append(
            {
                "name": name,
                "file_path": str(embodiment_path),
                "planner": str(embodiment_config.get("planner", "mplib_RRT")),
            }
        )

    return runtime_info


def required_runtime_modules(runtime_info: list[dict[str, str]], config: dict[str, Any]) -> list[str]:
    # RMBench/envs/robot/robot.py imports CuroboPlanner at module import time,
    # and aloha-agilex also selects the curobo planner in its embodiment config.
    modules = {"sapien", "mplib", "open3d", "curobo"}
    if any(item["planner"] == "curobo" for item in runtime_info):
        modules.add("curobo")
    if config.get("data_type", {}).get("pointcloud", False):
        modules.add("pytorch3d")
    return sorted(modules)


def assert_required_modules_available(module_names: list[str]) -> None:
    missing = [name for name in module_names if importlib.util.find_spec(name) is None]
    if not missing:
        return

    message = [
        "Missing runtime module(s) before RMBench recollection: " + ", ".join(missing),
        "The current cover_blocks/demo_clean overlay uses aloha-agilex; RMBench loads CuroboPlanner "
        "from envs.robot.robot before data collection starts.",
    ]
    if "curobo" in missing:
        message.extend(
            [
                "Install Curobo in the Chronos conda environment before running recollection.",
                "Keep RMBench/envs read-only; install from NVlabs/curobo v0.7.8 outside the official RMBench tree.",
            ]
        )
    if "pytorch3d" in missing:
        message.append(
            "Install PyTorch3D in the Chronos conda environment; RMBench pointcloud FPS exits when pytorch3d is missing."
        )
    raise SystemExit("\n".join(message))


def absolutize_optional_asset_path(value: Any, official_embodiment_root: Path) -> Any:
    if value is None:
        return None
    path = Path(str(value))
    if path.is_absolute():
        return str(path)
    return str((official_embodiment_root / path).resolve())


def write_text_if_changed(path: Path, text: str) -> None:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.write_text(text, encoding="utf-8")


def prepare_aloha_asset_overlay(repo_root: Path, rmbench_root: Path, robot_file: str) -> str:
    official_root = resolve_embodiment_path(rmbench_root, robot_file)
    overlay_root = repo_root / "repro" / "chronos_rmb" / "outputs" / "asset_overlays" / "aloha-agilex"
    overlay_root.mkdir(parents=True, exist_ok=True)

    config = load_yaml(official_root / "config.yml")
    config["urdf_path"] = absolutize_optional_asset_path(config.get("urdf_path"), official_root)
    config["srdf_path"] = absolutize_optional_asset_path(config.get("srdf_path"), official_root)
    with (overlay_root / "config.yml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)

    for name in ("curobo.yml", "curobo_left.yml", "curobo_right.yml"):
        template_path = official_root / name.replace(".yml", "_tmp.yml")
        source_path = template_path if template_path.exists() else official_root / name
        if not source_path.exists():
            continue
        content = source_path.read_text(encoding="utf-8")
        content = content.replace("${ASSETS_PATH}", str(rmbench_root))
        content = content.replace("$ASSETS_PATH", str(rmbench_root))
        write_text_if_changed(overlay_root / name, content)

    return str(overlay_root)


def maybe_prepare_asset_overlay(
    collect_args: dict[str, Any],
    repo_root: Path,
    rmbench_root: Path,
    enabled: bool,
) -> dict[str, str]:
    if not enabled:
        return {}

    overlays: dict[str, str] = {}
    for key in ("left_robot_file", "right_robot_file"):
        robot_file = str(collect_args[key])
        if robot_file.rstrip("/").endswith("assets/embodiments/aloha-agilex"):
            overlay_path = prepare_aloha_asset_overlay(repo_root, rmbench_root, robot_file)
            collect_args[key] = overlay_path
            overlays[key] = overlay_path
    return overlays


def resolve_save_root(raw_save_root: str | None, config: dict[str, Any], repo_root: Path) -> Path:
    save_root = Path(raw_save_root) if raw_save_root else Path(str(config["save_path"]))
    if save_root.is_absolute():
        return save_root.resolve()
    return (repo_root / "RMBench" / save_root).resolve()


def assert_safe_save_root(save_root: Path, repo_root: Path) -> None:
    forbidden_roots = (
        repo_root / "RMBench" / "data",
        repo_root / "RMBench" / "policy",
        repo_root / "RMBench" / "script",
        repo_root / "RMBench" / "task_config",
        repo_root / "RMBench" / "envs",
    )
    for forbidden in forbidden_roots:
        if is_relative_to(save_root, forbidden.resolve()):
            raise ValueError(f"Refusing to write recollection output under read-only/default area: {save_root}")

    overlay_outputs = (repo_root / "repro" / "chronos_rmb" / "outputs").resolve()
    if is_relative_to(save_root, repo_root.resolve()) and not is_relative_to(save_root, overlay_outputs):
        raise ValueError(f"Repo-local recollection output must live under {overlay_outputs}: {save_root}")


def count_existing_seed_successes(episode_dir: Path) -> int:
    seed_file = episode_dir / "seed.txt"
    if not seed_file.exists():
        return 0
    return len([item for item in seed_file.read_text(encoding="utf-8").split() if item.strip()])


def count_existing_hdf5(episode_dir: Path) -> int:
    data_dir = episode_dir / "data"
    if not data_dir.exists():
        return 0
    return len(list(data_dir.glob("episode*.hdf5")))


class SingleLineProgress:
    def __init__(self, total: int, seed_initial: int, hdf5_initial: int) -> None:
        self.total = total
        self.seed_done = min(seed_initial, total)
        self.hdf5_done = min(hdf5_initial, total)
        self.seed_episode: int | str = "-"
        self.hdf5_episode: int | str = "-"
        self.closed = False
        self.render()

    def _bar(self, value: int, width: int = 24) -> str:
        filled = int(width * value / self.total) if self.total else width
        return "#" * filled + "-" * (width - filled)

    def render(self) -> None:
        if self.closed:
            return
        line = (
            f"seed/planning [{self._bar(self.seed_done)}] {self.seed_done}/{self.total} "
            f"episode={self.seed_episode} | "
            f"hdf5/pointcloud [{self._bar(self.hdf5_done)}] {self.hdf5_done}/{self.total} "
            f"episode={self.hdf5_episode}"
        )
        sys.stderr.write("\r\033[K" + line)
        sys.stderr.flush()

    def update_seed(self, episode: int) -> None:
        if self.seed_done < self.total:
            self.seed_done += 1
        self.seed_episode = episode
        self.render()

    def update_hdf5(self, episode: Any) -> None:
        if self.hdf5_done < self.total:
            self.hdf5_done += 1
        self.hdf5_episode = episode
        self.render()

    def close(self) -> None:
        if not self.closed:
            self.render()
            sys.stderr.write("\n")
            sys.stderr.flush()
            self.closed = True


def install_progress_bars(task: Any, collect_args: dict[str, Any], enabled: bool) -> list[Any]:
    if not enabled:
        return []

    total = int(collect_args["episode_num"])
    episode_dir = Path(str(collect_args["save_path"]))
    seed_initial = total if collect_args.get("use_seed") else count_existing_seed_successes(episode_dir)
    hdf5_initial = count_existing_hdf5(episode_dir)
    progress = SingleLineProgress(total=total, seed_initial=seed_initial, hdf5_initial=hdf5_initial)

    original_save_traj_data = task.save_traj_data
    original_merge_pkl_to_hdf5_video = task.merge_pkl_to_hdf5_video

    def save_traj_data_with_progress(idx: int) -> Any:
        result = original_save_traj_data(idx)
        progress.update_seed(idx)
        return result

    def merge_pkl_to_hdf5_video_with_progress(*args: Any, **kwargs: Any) -> Any:
        result = original_merge_pkl_to_hdf5_video(*args, **kwargs)
        progress.update_hdf5(getattr(task, "ep_num", "?"))
        return result

    task.save_traj_data = save_traj_data_with_progress
    task.merge_pkl_to_hdf5_video = merge_pkl_to_hdf5_video_with_progress
    return [progress]


def install_pointcloud_sampler(collect_module: Any, mode: str) -> dict[str, str]:
    if mode == "official":
        return {"mode": mode, "status": "official"}

    import numpy as np
    import torch

    camera_module = importlib.import_module("envs.camera.camera")

    def stride_fps(points: Any, num_points: int = 1024, use_cuda: bool = True) -> tuple[Any, Any]:
        point_count = int(points.shape[0])
        if point_count <= 0:
            sampled_points = np.zeros((num_points, 3), dtype=np.float32)
            indices = torch.zeros((1, num_points), dtype=torch.long)
            return sampled_points, indices
        if point_count >= num_points:
            indices_np = np.linspace(0, point_count - 1, num_points, dtype=np.int64)
        else:
            pad = np.full(num_points - point_count, point_count - 1, dtype=np.int64)
            indices_np = np.concatenate([np.arange(point_count, dtype=np.int64), pad])
        sampled_points = points[indices_np]
        indices = torch.from_numpy(indices_np.reshape(1, -1))
        return sampled_points, indices

    camera_module.fps = stride_fps
    return {"mode": mode, "status": "patched", "target": "envs.camera.camera.fps"}


def install_render_overrides(denoiser: str) -> dict[str, str]:
    if denoiser == "official":
        return {"denoiser": denoiser, "status": "official"}

    import sapien.render as sapien_render

    original_set_denoiser = sapien_render.set_ray_tracing_denoiser

    def set_ray_tracing_denoiser_override(name: str) -> Any:
        return original_set_denoiser(denoiser)

    sapien_render.set_ray_tracing_denoiser = set_ray_tracing_denoiser_override
    original_set_denoiser(denoiser)
    return {
        "denoiser": denoiser,
        "status": "patched",
        "target": "sapien.render.set_ray_tracing_denoiser",
    }


def ensure_ffmpeg_executable(repo_root: Path) -> dict[str, str]:
    existing = shutil.which("ffmpeg")
    if existing is not None:
        return {"status": "path", "executable": existing}

    try:
        import imageio_ffmpeg
    except ImportError as exc:
        raise RuntimeError(
            "ffmpeg executable is not on PATH and imageio-ffmpeg is not installed in the Chronos environment."
        ) from exc

    source = Path(imageio_ffmpeg.get_ffmpeg_exe()).resolve()
    if not source.exists():
        raise RuntimeError(f"imageio-ffmpeg returned a missing executable: {source}")

    runtime_bin = repo_root / "repro" / "chronos_rmb" / "outputs" / "runtime_bin"
    runtime_bin.mkdir(parents=True, exist_ok=True)
    ffmpeg_link = runtime_bin / "ffmpeg"
    if ffmpeg_link.exists() or ffmpeg_link.is_symlink():
        if ffmpeg_link.is_symlink() and ffmpeg_link.resolve() == source:
            pass
        else:
            ffmpeg_link.unlink()
    if not ffmpeg_link.exists():
        try:
            ffmpeg_link.symlink_to(source)
        except OSError:
            shutil.copy2(source, ffmpeg_link)
            ffmpeg_link.chmod(ffmpeg_link.stat().st_mode | 0o111)

    os.environ["PATH"] = str(runtime_bin) + os.pathsep + os.environ.get("PATH", "")
    resolved = shutil.which("ffmpeg")
    if resolved is None:
        raise RuntimeError(f"Could not expose ffmpeg executable via {runtime_bin}")
    return {"status": "imageio_ffmpeg_bridge", "executable": resolved, "source": str(source)}


def maybe_update_embodiment_paths(rmbench_root: Path, enabled: bool) -> None:
    if not enabled:
        return
    script = rmbench_root / "script" / "update_embodiment_config_path.py"
    subprocess.run([sys.executable, str(script)], cwd=str(rmbench_root), check=True)


def install_runtime_shims(repo_root: Path) -> Path | None:
    shim_root = repo_root / "repro" / "chronos_rmb" / "runtime_shims"
    sitecustomize_path = shim_root / "sitecustomize.py"
    if not sitecustomize_path.exists():
        return None

    shim_root_str = str(shim_root)
    current_pythonpath = os.environ.get("PYTHONPATH", "")
    pythonpath_parts = [part for part in current_pythonpath.split(os.pathsep) if part]
    if shim_root_str not in pythonpath_parts:
        os.environ["PYTHONPATH"] = os.pathsep.join([shim_root_str] + pythonpath_parts)
    if shim_root_str not in sys.path:
        sys.path.insert(0, shim_root_str)

    spec = importlib.util.spec_from_file_location("_chronos_runtime_sitecustomize", sitecustomize_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load runtime shim: {sitecustomize_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    install = getattr(module, "install", None)
    if callable(install):
        install()
    return shim_root


def build_collect_args(
    config: dict[str, Any],
    save_root: Path,
    task_name: str,
    task_config: str,
    collect_module: Any,
    repo_root: Path,
    rmbench_root: Path,
    use_asset_overlay: bool,
) -> tuple[Any, dict[str, Any]]:
    task = collect_module.class_decorator(task_name)
    collect_args = copy.deepcopy(config)
    collect_args["task_name"] = task_name

    embodiment_type = collect_args.get("embodiment")
    embodiment_config_path = Path(collect_module.CONFIGS_PATH) / "_embodiment_config.yml"
    with embodiment_config_path.open("r", encoding="utf-8") as f:
        embodiment_types = yaml.load(f, Loader=yaml.FullLoader)

    def get_embodiment_file(embodiment_name: str) -> str:
        robot_file = embodiment_types[embodiment_name]["file_path"]
        if robot_file is None:
            raise ValueError(f"Missing embodiment file path for {embodiment_name}")
        return robot_file

    if len(embodiment_type) == 1:
        collect_args["left_robot_file"] = get_embodiment_file(embodiment_type[0])
        collect_args["right_robot_file"] = get_embodiment_file(embodiment_type[0])
        collect_args["dual_arm_embodied"] = True
        embodiment_name = str(embodiment_type[0])
    elif len(embodiment_type) == 3:
        collect_args["left_robot_file"] = get_embodiment_file(embodiment_type[0])
        collect_args["right_robot_file"] = get_embodiment_file(embodiment_type[1])
        collect_args["embodiment_dis"] = embodiment_type[2]
        collect_args["dual_arm_embodied"] = False
        embodiment_name = str(embodiment_type[0]) + "+" + str(embodiment_type[1])
    else:
        raise ValueError("embodiment must contain one dual-arm entry or three single-arm entries")

    asset_overlays = maybe_prepare_asset_overlay(
        collect_args,
        repo_root=repo_root,
        rmbench_root=rmbench_root,
        enabled=use_asset_overlay,
    )

    collect_args["left_embodiment_config"] = collect_module.get_embodiment_config(collect_args["left_robot_file"])
    collect_args["right_embodiment_config"] = collect_module.get_embodiment_config(collect_args["right_robot_file"])
    collect_args["embodiment_name"] = embodiment_name
    collect_args["task_config"] = task_config
    collect_args["save_path"] = str(save_root / task_name / task_config)
    collect_args["asset_overlays"] = asset_overlays
    return task, collect_args


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=repo_root_from_script())
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Overlay YAML config. Defaults to repro/chronos_rmb/configs/recollect_demo_clean.local.yml.",
    )
    parser.add_argument("--task", default=TASK_NAME)
    parser.add_argument("--task-config", default=TASK_CONFIG)
    parser.add_argument("--save-root", default=None, help="Output root before task/task_config are appended.")
    parser.add_argument("--gpu-id", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--preflight",
        action="store_true",
        help="Check runtime modules and RMBench import/config construction without collecting data.",
    )
    parser.add_argument("--no-progress", action="store_true", help="Disable single-line progress display during recollection.")
    parser.add_argument(
        "--pointcloud-sampler",
        choices=("stride", "official"),
        default="stride",
        help="Pointcloud downsampler for local recollection. stride avoids slow PyTorch3D FPS in the HDF5 phase.",
    )
    parser.add_argument(
        "--ray-tracing-denoiser",
        choices=("none", "oidn", "optix", "official"),
        default="none",
        help="Ray tracing denoiser override. none avoids svulkan2 OIDN spam on CUDA-only OIDN-incompatible hosts.",
    )
    parser.add_argument(
        "--no-asset-overlay",
        action="store_true",
        help="Disable local asset overlay path rewriting for aloha-agilex Curobo YAML files.",
    )
    parser.add_argument(
        "--update-embodiment-paths",
        action="store_true",
        help="Run RMBench/script/update_embodiment_config_path.py before recollection.",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    rmbench_root = repo_root / "RMBench"
    config_path = args.config
    if config_path is None:
        config_path = repo_root / "repro" / "chronos_rmb" / "configs" / "recollect_demo_clean.local.yml"
    config_path = config_path.resolve()

    config = load_yaml(config_path)
    validate_recollection_config(config)
    embodiment_runtime = collect_embodiment_runtime_info(config, rmbench_root)
    runtime_modules = required_runtime_modules(embodiment_runtime, config)
    save_root = resolve_save_root(args.save_root, config, repo_root)
    assert_safe_save_root(save_root, repo_root)

    summary = {
        "repo_root": str(repo_root),
        "rmbench_root": str(rmbench_root),
        "config": str(config_path),
        "task": args.task,
        "task_config": args.task_config,
        "save_root": str(save_root),
        "episode_output_dir": str(save_root / args.task / args.task_config),
        "episode_num": config["episode_num"],
        "pcd_down_sample_num": config["pcd_down_sample_num"],
        "pointcloud": config["data_type"]["pointcloud"],
        "depth": config["data_type"]["depth"],
        "progress_bars": not args.no_progress,
        "pointcloud_sampler": args.pointcloud_sampler,
        "ray_tracing_denoiser": args.ray_tracing_denoiser,
        "asset_overlay": not args.no_asset_overlay,
        "embodiment_runtime": embodiment_runtime,
        "required_runtime_modules": runtime_modules,
    }
    if args.dry_run:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.gpu_id is not None:
        os.environ["CUDA_VISIBLE_DEVICES"] = str(args.gpu_id)

    maybe_update_embodiment_paths(rmbench_root, args.update_embodiment_paths)
    runtime_shim_root = install_runtime_shims(repo_root)
    if runtime_shim_root is not None:
        summary["runtime_shims"] = str(runtime_shim_root)
    summary["ffmpeg"] = ensure_ffmpeg_executable(repo_root)
    assert_required_modules_available(runtime_modules)
    os.chdir(rmbench_root)
    sys.path.insert(0, str(rmbench_root))
    collect_module = importlib.import_module("script.collect_data")
    render_overrides = install_render_overrides(args.ray_tracing_denoiser)
    summary["render_overrides"] = render_overrides
    pointcloud_sampler = install_pointcloud_sampler(collect_module, args.pointcloud_sampler)
    summary["pointcloud_sampler_info"] = pointcloud_sampler

    task, collect_args = build_collect_args(
        config,
        save_root,
        args.task,
        args.task_config,
        collect_module,
        repo_root=repo_root,
        rmbench_root=rmbench_root,
        use_asset_overlay=not args.no_asset_overlay,
    )
    summary["asset_overlays"] = collect_args.get("asset_overlays", {})

    if args.preflight:
        summary["preflight"] = "ok"
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    bars = install_progress_bars(task, collect_args, enabled=not args.no_progress)
    try:
        collect_module.run(task, collect_args)
    finally:
        for bar in bars:
            bar.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import importlib
import importlib.util
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import yaml


TASK_NAME = "cover_blocks"
TASK_CONFIG = "demo_clean_eval_smoke"
DEFAULT_CKPT_SETTING = "phase3_train_smoke_last"


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parents[3]


def set_default_env(root: Path) -> None:
    repro_root = root / "repro" / "chronos_rmb"
    output_root = repro_root / "outputs"
    data_root = output_root / "recollected_data"
    data_dir = data_root / "cover_blocks" / "demo_clean" / "data"

    os.environ.setdefault("CHRONOS_REPO_ROOT", str(root))
    os.environ.setdefault("RMBENCH_ROOT", str(root / "RMBench"))
    os.environ.setdefault("CHRONOS_REPRO_ROOT", str(repro_root))
    os.environ.setdefault("CHRONOS_OUTPUT_ROOT", str(output_root))
    os.environ.setdefault("CHRONOS_DATA_ROOT", str(data_root))
    os.environ.setdefault("CHRONOS_COVER_BLOCKS_DATA_DIR", str(data_dir))
    os.environ.setdefault("CHRONOS_COVER_BLOCKS_TRAIN_DIR", str(data_dir / "train"))
    os.environ.setdefault("CHRONOS_COVER_BLOCKS_TEST_DIR", str(data_dir / "test"))
    os.environ.setdefault(
        "CHRONOS_SCALER_PATH",
        str(output_root / "scalers" / "scaler_cover_blocks_ee_3d.pth"),
    )


def expand_value(value: Any) -> Any:
    if isinstance(value, str):
        return os.path.expanduser(os.path.expandvars(value))
    if isinstance(value, list):
        return [expand_value(item) for item in value]
    if isinstance(value, dict):
        return {key: expand_value(item) for key, item in value.items()}
    return value


def load_yaml_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a YAML mapping: {path}")
    return expand_value(data)


def required_path(config: dict[str, Any], key: str, root: Path, must_exist: bool) -> Path:
    raw = config.get(key)
    if raw in (None, ""):
        raise ValueError(f"Missing required config key: {key}")
    if "$" in str(raw):
        raise ValueError(f"Unresolved environment variable in {key}: {raw}")
    path = Path(str(raw))
    if not path.is_absolute():
        path = root / path
    path = path.resolve()
    if must_exist and not path.exists():
        raise FileNotFoundError(f"{key} does not exist: {path}")
    return path


def is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def add_rmbench_paths(rmbench_root: Path) -> None:
    paths = (
        rmbench_root,
        rmbench_root / "policy",
        rmbench_root / "policy" / "Chronos",
        rmbench_root / "script",
        rmbench_root / "description" / "utils",
    )
    for path in reversed(paths):
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)


def add_local_script_path() -> None:
    script_dir = Path(__file__).resolve().parent
    script_dir_str = str(script_dir)
    if script_dir_str not in sys.path:
        sys.path.insert(0, script_dir_str)


def required_runtime_modules(task_config: dict[str, Any], pointcloud_sampler: str) -> list[str]:
    modules = {"cv2", "curobo", "mplib", "open3d", "sapien", "torch"}
    if task_config.get("data_type", {}).get("pointcloud", False) and pointcloud_sampler == "official":
        modules.add("pytorch3d")
    return sorted(modules)


def assert_modules_available(module_names: list[str]) -> None:
    missing = [name for name in module_names if importlib.util.find_spec(name) is None]
    if missing:
        raise SystemExit("Missing runtime module(s) before RMBench eval: " + ", ".join(missing))


def resolve_embodiment_file(rmbench_root: Path, robot_file: str) -> str:
    path = Path(robot_file)
    if path.is_absolute():
        return str(path.resolve())
    return str((rmbench_root / path).resolve())


def build_eval_args(
    eval_module: Any,
    deploy_config: dict[str, Any],
    task_config: dict[str, Any],
    repo_root: Path,
    rmbench_root: Path,
) -> tuple[dict[str, Any], dict[str, str]]:
    from recollect_cover_blocks_demo_clean import maybe_prepare_asset_overlay

    eval_args = copy.deepcopy(task_config)
    task_name = str(deploy_config.get("task_name", TASK_NAME))
    task_config_name = str(deploy_config.get("task_config", TASK_CONFIG))
    ckpt_setting = str(deploy_config.get("ckpt_setting", DEFAULT_CKPT_SETTING))

    eval_args["task_name"] = task_name
    eval_args["task_config"] = task_config_name
    eval_args["ckpt_setting"] = ckpt_setting
    eval_args["policy_name"] = str(deploy_config.get("policy_name", "Chronos"))

    embodiment_type = eval_args.get("embodiment")
    if not isinstance(embodiment_type, list):
        raise ValueError("task config key 'embodiment' must be a list")

    registry_path = Path(eval_module.CONFIGS_PATH) / "_embodiment_config.yml"
    with registry_path.open("r", encoding="utf-8") as f:
        embodiment_registry = yaml.load(f, Loader=yaml.FullLoader)

    def get_embodiment_file(name: str) -> str:
        entry = embodiment_registry.get(name)
        if not isinstance(entry, dict) or not entry.get("file_path"):
            raise ValueError(f"Missing embodiment file path for {name}")
        return resolve_embodiment_file(rmbench_root, str(entry["file_path"]))

    if len(embodiment_type) == 1:
        eval_args["left_robot_file"] = get_embodiment_file(str(embodiment_type[0]))
        eval_args["right_robot_file"] = get_embodiment_file(str(embodiment_type[0]))
        eval_args["dual_arm_embodied"] = True
        embodiment_name = str(embodiment_type[0])
    elif len(embodiment_type) == 3:
        eval_args["left_robot_file"] = get_embodiment_file(str(embodiment_type[0]))
        eval_args["right_robot_file"] = get_embodiment_file(str(embodiment_type[1]))
        eval_args["embodiment_dis"] = embodiment_type[2]
        eval_args["dual_arm_embodied"] = False
        embodiment_name = str(embodiment_type[0]) + "+" + str(embodiment_type[1])
    else:
        raise ValueError("embodiment must contain one dual-arm entry or three single-arm entries")

    asset_overlays = maybe_prepare_asset_overlay(
        eval_args,
        repo_root=repo_root,
        rmbench_root=rmbench_root,
        enabled=bool(deploy_config.get("use_asset_overlay", True)),
    )

    eval_args["left_embodiment_config"] = eval_module.get_embodiment_config(eval_args["left_robot_file"])
    eval_args["right_embodiment_config"] = eval_module.get_embodiment_config(eval_args["right_robot_file"])

    camera_path = Path(eval_module.CONFIGS_PATH) / "_camera_config.yml"
    with camera_path.open("r", encoding="utf-8") as f:
        camera_config = yaml.load(f, Loader=yaml.FullLoader)
    head_camera_type = eval_args["camera"]["head_camera_type"]
    eval_args["head_camera_h"] = camera_config[head_camera_type]["h"]
    eval_args["head_camera_w"] = camera_config[head_camera_type]["w"]
    eval_args["embodiment_name"] = embodiment_name
    eval_args["asset_overlays"] = asset_overlays
    return eval_args, asset_overlays


def build_usr_args(deploy_config: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    usr_args = copy.deepcopy(deploy_config)
    if args.gpu_id is not None:
        usr_args["gpu_id"] = args.gpu_id
    if args.seed is not None:
        usr_args["seed"] = args.seed
    return usr_args


def validate(
    deploy_config: dict[str, Any],
    task_config: dict[str, Any],
    root: Path,
    episodes: int,
) -> dict[str, Any]:
    if episodes < 1 or episodes > 5:
        raise ValueError(f"Phase 4 smoke eval episodes must be 1-5, got {episodes}")

    ckpt_path = required_path(deploy_config, "ckpt_path", root, must_exist=True)
    scaler_path = required_path(deploy_config, "scaler_path", root, must_exist=True)
    task_config_path = required_path(deploy_config, "task_config_path", root, must_exist=True)
    output_root = required_path(deploy_config, "output_root", root, must_exist=False)
    allowed_output_root = (root / "repro" / "chronos_rmb" / "outputs").resolve()
    if not is_relative_to(output_root, allowed_output_root):
        raise ValueError(f"Eval output_root must be under {allowed_output_root}: {output_root}")

    for key in ("domain_randomization", "camera", "data_type", "embodiment"):
        if key not in task_config:
            raise ValueError(f"Missing required task config key: {key}")
    if not task_config.get("data_type", {}).get("pointcloud", False):
        raise ValueError("Phase 4 Chronos eval smoke requires data_type.pointcloud=true")

    return {
        "ckpt_path": str(ckpt_path),
        "scaler_path": str(scaler_path),
        "task_config_path": str(task_config_path),
        "output_root": str(output_root),
    }


def run_eval(
    deploy_config: dict[str, Any],
    task_config: dict[str, Any],
    paths: dict[str, Any],
    args: argparse.Namespace,
    repo_root: Path,
) -> Path:
    from recollect_cover_blocks_demo_clean import (
        ensure_ffmpeg_executable,
        install_pointcloud_sampler,
        install_render_overrides,
        install_runtime_shims,
    )

    rmbench_root = repo_root / "RMBench"
    output_root = Path(paths["output_root"])
    output_root.mkdir(parents=True, exist_ok=True)

    usr_args = build_usr_args(deploy_config, args)
    gpu_id = usr_args.get("gpu_id")
    if gpu_id is not None:
        os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu_id)

    install_runtime_shims(repo_root)
    os.chdir(rmbench_root)
    add_rmbench_paths(rmbench_root)
    eval_module = importlib.import_module("script.eval_policy")
    render_info = install_render_overrides(str(deploy_config.get("ray_tracing_denoiser", "none")))
    pointcloud_info = install_pointcloud_sampler(None, str(deploy_config.get("pointcloud_sampler", "stride")))

    eval_args, asset_overlays = build_eval_args(
        eval_module,
        deploy_config=deploy_config,
        task_config=task_config,
        repo_root=repo_root,
        rmbench_root=rmbench_root,
    )

    if eval_args.get("eval_video_log"):
        ensure_ffmpeg_executable(repo_root)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_name = str(usr_args.get("task_name", deploy_config.get("task_name", TASK_NAME)))
    policy_name = str(usr_args.get("policy_name", deploy_config.get("policy_name", "Chronos")))
    task_config_name = str(usr_args.get("task_config", deploy_config.get("task_config", TASK_CONFIG)))
    ckpt_setting = str(usr_args.get("ckpt_setting", deploy_config.get("ckpt_setting", DEFAULT_CKPT_SETTING)))
    save_dir = output_root / "eval_result" / task_name / policy_name / task_config_name / ckpt_setting / timestamp
    save_dir.mkdir(parents=True, exist_ok=True)

    log_file = save_dir / "eval_log.txt"
    eval_args["log_file"] = str(log_file)
    if eval_args.get("eval_video_log"):
        eval_args["eval_video_save_dir"] = save_dir

    with log_file.open("w", encoding="utf-8") as f:
        f.write(f"Eval log for {task_name} | {policy_name} | {task_config_name} | {ckpt_setting}\n")
        f.write(f"Timestamp: {timestamp}\n")
        f.write(f"Episodes: {args.episodes}\n")
        f.write(f"Checkpoint: {paths['ckpt_path']}\n")
        f.write(f"Scaler: {paths['scaler_path']}\n")
        f.write(f"Render override: {json.dumps(render_info, sort_keys=True)}\n")
        f.write(f"Pointcloud sampler: {json.dumps(pointcloud_info, sort_keys=True)}\n")
        f.write(f"Asset overlays: {json.dumps(asset_overlays, sort_keys=True)}\n\n")

    print(json.dumps({
        "mode": "run",
        "task_name": task_name,
        "task_config": task_config_name,
        "episodes": args.episodes,
        "seed": usr_args.get("seed"),
        "gpu_id": usr_args.get("gpu_id"),
        "ckpt_path": paths["ckpt_path"],
        "scaler_path": paths["scaler_path"],
        "save_dir": str(save_dir),
        "render_override": render_info,
        "pointcloud_sampler": pointcloud_info,
        "asset_overlays": asset_overlays,
    }, indent=2, ensure_ascii=False))

    task_env = eval_module.class_decorator(task_name)
    usr_args["left_arm_dim"] = len(eval_args["left_embodiment_config"]["arm_joints_name"][0])
    usr_args["right_arm_dim"] = len(eval_args["right_embodiment_config"]["arm_joints_name"][1])
    usr_args["ckpt_path"] = paths["ckpt_path"]
    usr_args["scaler_path"] = paths["scaler_path"]

    get_model = eval_module.eval_function_decorator(policy_name, "get_model")
    model = get_model(usr_args)

    st_seed = 100000 * (1 + int(usr_args.get("seed", 42)))
    st_seed, suc_num, task_total_reward = eval_module.eval_policy(
        task_name,
        task_env,
        eval_args,
        model,
        st_seed,
        test_num=args.episodes,
        video_size=None,
        instruction_type=str(usr_args.get("instruction_type", "unseen")),
    )

    result_path = save_dir / "_result.txt"
    with result_path.open("w", encoding="utf-8") as f:
        f.write(f"Timestamp: {timestamp}\n\n")
        f.write(f"Instruction Type: {usr_args.get('instruction_type', 'unseen')}\n\n")
        f.write(f"Success Rate: {float(suc_num) / float(args.episodes)}\n")
        rewards = task_total_reward / args.episodes
        if np.isscalar(rewards):
            f.write(f"Reward: {float(rewards)}\n")
        else:
            for reward in np.asarray(rewards, dtype=float).reshape(-1):
                f.write(f"Reward: {reward}\n")

    print(f"Data has been saved to {result_path}")
    return save_dir


def parse_args() -> argparse.Namespace:
    default_config = repo_root_from_script() / "repro" / "chronos_rmb" / "configs" / "deploy_policy.local.yml"
    parser = argparse.ArgumentParser(description="Chronos Phase 4 local RMBench eval smoke wrapper.")
    parser.add_argument("--config", type=Path, default=default_config)
    parser.add_argument("--run", action="store_true", help="Start eval. Without this flag, only dry-run checks run.")
    parser.add_argument("--episodes", type=int, default=None, help="Eval episodes for Phase 4 smoke, capped to 1-5.")
    parser.add_argument("--gpu-id", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--skip-runtime-module-check",
        action="store_true",
        help="Only skip importlib module availability checks during dry-run.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = repo_root_from_script()
    set_default_env(repo_root)
    add_local_script_path()

    config_path = args.config.resolve()
    deploy_config = load_yaml_config(config_path)
    if args.episodes is None:
        args.episodes = int(deploy_config.get("episodes", 1))

    task_config_path = required_path(deploy_config, "task_config_path", repo_root, must_exist=True)
    task_config = load_yaml_config(task_config_path)
    paths = validate(deploy_config, task_config, repo_root, args.episodes)
    modules = required_runtime_modules(task_config, str(deploy_config.get("pointcloud_sampler", "stride")))
    if not args.skip_runtime_module_check:
        assert_modules_available(modules)

    if not args.run:
        print(json.dumps({
            "mode": "dry-run",
            "config": str(config_path),
            "task_name": deploy_config.get("task_name", TASK_NAME),
            "task_config": deploy_config.get("task_config", TASK_CONFIG),
            "episodes": args.episodes,
            "seed": deploy_config.get("seed"),
            "gpu_id": deploy_config.get("gpu_id"),
            "paths": paths,
            "runtime_modules": modules,
            "ray_tracing_denoiser": deploy_config.get("ray_tracing_denoiser", "none"),
            "pointcloud_sampler": deploy_config.get("pointcloud_sampler", "stride"),
            "use_asset_overlay": bool(deploy_config.get("use_asset_overlay", True)),
            "dry_run": "no eval started",
        }, indent=2, ensure_ascii=False))
        return 0

    run_eval(deploy_config, task_config, paths, args, repo_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

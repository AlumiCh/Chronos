#!/usr/bin/env python3
"""Prepare and smoke-check the local RMBench cover_blocks demo_clean data."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import h5py
import torch


sys.dont_write_bytecode = True

OBS_KEYS = (
    "ee_l_x",
    "ee_l_y",
    "ee_l_z",
    "ee_l_qw",
    "ee_l_qx",
    "ee_l_qy",
    "ee_l_qz",
    "gripper_l",
    "ee_r_x",
    "ee_r_y",
    "ee_r_z",
    "ee_r_qw",
    "ee_r_qx",
    "ee_r_qy",
    "ee_r_qz",
    "gripper_r",
)


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parents[3]


def episode_sort_key(path: Path) -> tuple[int, str]:
    match = re.search(r"episode(\d+)\.hdf5$", path.name)
    if match is None:
        return (10**9, path.name)
    return (int(match.group(1)), path.name)


def infer_split_counts(total: int, train_count: int | None, test_count: int | None) -> tuple[int, int, str]:
    if train_count is not None and test_count is not None:
        return train_count, test_count, "explicit"
    if train_count is not None:
        return train_count, total - train_count, "explicit_train_count"
    if test_count is not None:
        return total - test_count, test_count, "explicit_test_count"
    if total >= 55:
        return 50, 5, "upstream_readme_50_5"
    if total >= 10:
        return int(total * 0.8), total - int(total * 0.8), "local_smoke_80_20"
    if total >= 2:
        return total - 1, 1, "small_local_holdout"
    raise ValueError(f"Need at least two HDF5 files for train/test split, found {total}.")


def sync_symlink_dir(directory: Path, targets: list[Path]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    expected = {target.name: target for target in targets}

    for existing in directory.glob("*.hdf5"):
        if existing.name in expected:
            continue
        if existing.is_symlink():
            existing.unlink()
            continue
        raise FileExistsError(f"Unexpected non-symlink HDF5 in split dir: {existing}")

    for target in targets:
        link = directory / target.name
        rel_target = Path("..") / target.name
        if link.exists() or link.is_symlink():
            if link.is_symlink() and os.readlink(link) == str(rel_target):
                continue
            raise FileExistsError(f"Refusing to replace existing split entry: {link}")
        link.symlink_to(rel_target)


def h5_shape_dict(dataset: h5py.Dataset) -> dict[str, Any]:
    return {"shape": list(dataset.shape), "dtype": str(dataset.dtype)}


def inspect_hdf5(path: Path) -> dict[str, Any]:
    required = (
        "endpose/left_endpose",
        "endpose/left_gripper",
        "endpose/right_endpose",
        "endpose/right_gripper",
    )
    with h5py.File(path, "r") as root:
        pointcloud_key = "pointcloud" if "pointcloud" in root else "observation/pointcloud"
        keys: dict[str, Any] = {
            key: h5_shape_dict(root[key])
            for key in required
        }
        keys[pointcloud_key] = h5_shape_dict(root[pointcloud_key])
        top_level_keys = sorted(root.keys())
    return {
        "path": str(path),
        "top_level_keys": top_level_keys,
        "required_keys": keys,
    }


def build_lowdim_dict(future_steps: int) -> dict[str, Any]:
    lowdim: dict[str, Any] = {key: 1 for key in OBS_KEYS}
    for key in OBS_KEYS:
        lowdim[f"{key}_act"] = (future_steps, 1)
    return lowdim


def tensor_summary(tensor: torch.Tensor) -> dict[str, Any]:
    return {
        "shape": list(tensor.shape),
        "dtype": str(tensor.dtype).replace("torch.", ""),
        "finite": bool(torch.isfinite(tensor).all().item()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=repo_root_from_script())
    parser.add_argument("--data-root", type=Path, default=None)
    parser.add_argument("--task", default="cover_blocks")
    parser.add_argument("--task-config", default="demo_clean")
    parser.add_argument("--train-count", type=int, default=None)
    parser.add_argument("--test-count", type=int, default=None)
    parser.add_argument("--future-steps", type=int, default=16)
    parser.add_argument("--num-workers", type=int, default=0)
    parser.add_argument("--skip-scaler", action="store_true")
    parser.add_argument("--scaler-output", type=Path, default=None)
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    data_root = args.data_root
    if data_root is None:
        data_root = Path(os.environ.get("CHRONOS_DATA_ROOT", repo_root / "RMBench" / "data" / "data"))
    data_root = data_root.resolve()

    task_data_dir = data_root / args.task / args.task_config / "data"
    source_files = sorted(task_data_dir.glob("episode*.hdf5"), key=episode_sort_key)
    if not source_files:
        raise FileNotFoundError(f"No flat episode*.hdf5 files found in {task_data_dir}")

    train_count, test_count, split_mode = infer_split_counts(
        len(source_files), args.train_count, args.test_count
    )
    if train_count <= 0 or test_count <= 0 or train_count + test_count > len(source_files):
        raise ValueError(
            f"Invalid split train={train_count}, test={test_count}, total={len(source_files)}"
        )

    train_files = source_files[:train_count]
    test_files = source_files[train_count:train_count + test_count]
    train_dir = task_data_dir / "train"
    test_dir = task_data_dir / "test"
    sync_symlink_dir(train_dir, train_files)
    sync_symlink_dir(test_dir, test_files)

    chronos_policy_dir = repo_root / "RMBench" / "policy" / "Chronos"
    sys.path.insert(0, str(chronos_policy_dir))
    from M_dataset_robotwin3D_E import PointCloudTrajectoryDataset, parallel_collate_fn_3d
    from scaler_M import Scaler

    train_dataset = PointCloudTrajectoryDataset(
        root_dir=str(train_dir),
        mode="train",
        future_steps=args.future_steps,
        scaler=None,
    )
    test_dataset = PointCloudTrajectoryDataset(
        root_dir=str(test_dir),
        mode="test",
        future_steps=args.future_steps,
        scaler=None,
    )
    first_item = train_dataset[0]
    second_item = train_dataset[min(1, len(train_dataset) - 1)]
    try:
        batch = parallel_collate_fn_3d([first_item, second_item])
        collate_summary: dict[str, Any] = {
            "ok": True,
            "batch": {
                key: tensor_summary(value)
                for key, value in batch.items()
            },
        }
    except Exception as exc:
        collate_summary = {
            "ok": False,
            "error_type": type(exc).__name__,
            "error": str(exc),
        }

    scaler_summary: dict[str, Any] | None = None
    if not args.skip_scaler:
        scaler_output = args.scaler_output
        if scaler_output is None:
            scaler_output = (
                repo_root
                / "repro"
                / "chronos_rmb"
                / "outputs"
                / "scalers"
                / f"scaler_{args.task}_ee_3d.pth"
            )
        scaler_output = scaler_output.resolve()
        scaler_output.parent.mkdir(parents=True, exist_ok=True)
        scaler = Scaler(lowdim_dict=build_lowdim_dict(args.future_steps))
        scaler_dataset = PointCloudTrajectoryDataset(
            root_dir=str(train_dir),
            mode="train",
            future_steps=args.future_steps,
            scaler=scaler,
        )
        scaler_dataset.fit_scaler(num_workers=args.num_workers)
        scaler_dataset.save_scaler(str(scaler_output))

        loaded_scaler = Scaler(lowdim_dict=build_lowdim_dict(args.future_steps))
        loaded_scaler.load(str(scaler_output))
        normalized_dataset = PointCloudTrajectoryDataset(
            root_dir=str(train_dir),
            mode="train_loaded_scaler",
            future_steps=args.future_steps,
            scaler=loaded_scaler,
        )
        normalized_item = normalized_dataset[0]
        scaler_summary = {
            "path": str(scaler_output),
            "exists": scaler_output.exists(),
            "size_bytes": scaler_output.stat().st_size,
            "mean_key_count": len(loaded_scaler.mean_dict),
            "std_key_count": len(loaded_scaler.std_dict),
            "normalized_first_item": {
                key: tensor_summary(value)
                for key, value in normalized_item.items()
            },
        }

    summary = {
        "repo_root": str(repo_root),
        "data_root": str(data_root),
        "task_data_dir": str(task_data_dir),
        "source_file_count": len(source_files),
        "split": {
            "mode": split_mode,
            "train_count": len(train_files),
            "test_count": len(test_files),
            "train_dir": str(train_dir),
            "test_dir": str(test_dir),
            "train_files": [path.name for path in train_files],
            "test_files": [path.name for path in test_files],
        },
        "hdf5_sample": inspect_hdf5(train_files[0]),
        "dataset_smoke": {
            "train_len": len(train_dataset),
            "test_len": len(test_dataset),
            "first_item": {
                key: tensor_summary(value)
                for key, value in first_item.items()
            },
            "collate": collate_summary,
        },
        "scaler": scaler_summary,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

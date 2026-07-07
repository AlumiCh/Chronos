#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import os
import sys
from pathlib import Path
from typing import Any

import torch
import yaml
from torch.utils.data import DataLoader, Dataset


OBS_KEYS = [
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
]
ACT_KEYS = [f"{key}_act" for key in OBS_KEYS]


def repo_root() -> Path:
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


def add_policy_path(root: Path) -> None:
    policy_dir = root / "RMBench" / "policy" / "Chronos"
    sys.path.insert(0, str(policy_dir))


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a mapping: {path}")
    return expand_value(data)


def expand_value(value: Any) -> Any:
    if isinstance(value, str):
        return os.path.expanduser(os.path.expandvars(value))
    if isinstance(value, list):
        return [expand_value(item) for item in value]
    if isinstance(value, dict):
        return {key: expand_value(item) for key, item in value.items()}
    return value


def get_nested(config: dict[str, Any], path: str, default: Any = None) -> Any:
    current: Any = config
    for key in path.split("."):
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def required_path(config: dict[str, Any], key: str, root: Path, must_exist: bool) -> Path:
    raw = get_nested(config, key)
    if not raw:
        raise ValueError(f"Missing required config key: {key}")
    if "$" in str(raw):
        raise ValueError(f"Unresolved environment variable in {key}: {raw}")
    path = Path(raw)
    if not path.is_absolute():
        path = root / path
    path = path.resolve()
    if must_exist and not path.exists():
        raise FileNotFoundError(f"{key} does not exist: {path}")
    return path


def lowdim_dict(future_steps: int) -> dict[str, Any]:
    result: dict[str, Any] = {key: 1 for key in OBS_KEYS}
    result.update({key: (future_steps, 1) for key in ACT_KEYS})
    return result


class LimitedTrajectoryDataset(Dataset):
    def __init__(
        self,
        base: Dataset,
        max_trajectories: int | None,
        max_frames: int | None,
    ) -> None:
        self.base = base
        limit = len(base) if max_trajectories is None else min(len(base), max_trajectories)
        self.indices = list(range(limit))
        self.max_frames = max_frames

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, idx: int) -> dict[str, torch.Tensor]:
        item = self.base[self.indices[idx]]
        if self.max_frames is None:
            return item
        frame_count = min(int(self.max_frames), item["obs"].shape[0])
        return {
            "obs": item["obs"][:frame_count],
            "actions": item["actions"][:frame_count],
            "point_cloud": item["point_cloud"][:frame_count],
            "mask": item["mask"][:frame_count],
        }


def build_datasets(config: dict[str, Any], root: Path):
    from M_dataset_robotwin3D_E import PointCloudTrajectoryDataset, parallel_collate_fn_3d
    from scaler_M import Scaler

    future_steps = int(get_nested(config, "model.future_steps", 16))
    max_frames = get_nested(config, "data.max_frames_per_trajectory")
    if max_frames is not None:
        max_frames = int(max_frames)
        if max_frames < future_steps:
            raise ValueError("data.max_frames_per_trajectory must be >= model.future_steps")

    train_dir = required_path(config, "data.train_dir", root, must_exist=True)
    val_dir = required_path(config, "data.val_dir", root, must_exist=True)
    scaler_path = required_path(config, "data.scaler_path", root, must_exist=True)

    scaler = Scaler(lowdim_dict=lowdim_dict(future_steps))
    scaler.load(str(scaler_path))

    train_base = PointCloudTrajectoryDataset(
        root_dir=str(train_dir),
        mode="train",
        future_steps=future_steps,
        scaler=scaler,
    )
    val_base = PointCloudTrajectoryDataset(
        root_dir=str(val_dir),
        mode="test",
        future_steps=future_steps,
        scaler=scaler,
    )

    train_dataset = LimitedTrajectoryDataset(
        train_base,
        get_nested(config, "data.max_train_trajectories"),
        max_frames,
    )
    val_dataset = LimitedTrajectoryDataset(
        val_base,
        get_nested(config, "data.max_val_trajectories"),
        max_frames,
    )
    return train_dataset, val_dataset, scaler, parallel_collate_fn_3d


def build_mamba_config(config: dict[str, Any]):
    from mamba_policy_par_3D_IMLE import MambaConfig

    mamba_config = MambaConfig()
    for key in ("embed_dim", "d_model", "action_dim", "lowdim_dim", "num_blocks", "future_steps"):
        if get_nested(config, f"model.{key}") is not None:
            setattr(mamba_config, key, get_nested(config, f"model.{key}"))
    return mamba_config


def dry_run(config: dict[str, Any], root: Path) -> None:
    from train_par_3D_IMLE_EE import LitMambaParallel, WarmupEMACallback
    from mamba_policy_par_3D_IMLE import MambaConfig

    train_dataset, val_dataset, scaler, collate_fn = build_datasets(config, root)
    if len(train_dataset) == 0:
        raise ValueError("Training dataset is empty after smoke limits")
    if len(val_dataset) == 0:
        raise ValueError("Validation dataset is empty after smoke limits")

    train_item = train_dataset[0]
    val_item = val_dataset[0]
    batch = collate_fn([train_item])
    model_scaler = copy.deepcopy(scaler)
    if torch.cuda.is_available():
        model_scaler.to("cuda:0")
        _ = train_dataset[0]
    first_mean = next(iter(scaler.mean_dict.values()))
    model_first_mean = next(iter(model_scaler.mean_dict.values()))
    checkpoint_dir = required_path(config, "output.checkpoint_dir", root, must_exist=False)
    log_dir = required_path(config, "output.log_dir", root, must_exist=False)

    print("[dry-run] no training was started")
    print(f"[dry-run] train trajectories used: {len(train_dataset)}")
    print(f"[dry-run] val trajectories used: {len(val_dataset)}")
    print(f"[dry-run] train obs shape: {tuple(train_item['obs'].shape)}")
    print(f"[dry-run] train actions shape: {tuple(train_item['actions'].shape)}")
    print(f"[dry-run] train point_cloud shape: {tuple(train_item['point_cloud'].shape)}")
    print(f"[dry-run] val point_cloud shape: {tuple(val_item['point_cloud'].shape)}")
    print(f"[dry-run] collated point_cloud shape: {tuple(batch['point_cloud'].shape)}")
    print(f"[dry-run] checkpoint dir: {checkpoint_dir}")
    print(f"[dry-run] log dir: {log_dir}")
    print(f"[dry-run] cuda available: {torch.cuda.is_available()}")
    print(
        "[dry-run] scaler devices: "
        f"dataset={first_mean.device}, model_copy={model_first_mean.device}"
    )
    print(
        "[dry-run] train module import: "
        f"{LitMambaParallel.__name__}, {WarmupEMACallback.__name__}, {MambaConfig.__name__}"
    )


def build_model(config: dict[str, Any], scaler):
    import torch.optim
    import torch.optim.lr_scheduler
    from train_par_3D_IMLE_EE import LitMambaParallel

    class _SmokeLitMambaParallel(LitMambaParallel):
        def __init__(self, mamba_config, scaler_obj) -> None:
            super().__init__(mamba_config, scaler=scaler_obj)
            self.lr = float(get_nested(config, "training.learning_rate", 1.7e-4))
            self.weight_decay = float(get_nested(config, "training.weight_decay", 1e-4))
            self.smoke_warmup_epochs = int(get_nested(config, "training.warmup_epochs", 1))
            self.smoke_eta_min = float(get_nested(config, "training.eta_min", 3e-5))

        def configure_optimizers(self):
            optimizer = torch.optim.AdamW(
                filter(lambda p: p.requires_grad, self.policy.parameters()),
                lr=self.lr,
                weight_decay=self.weight_decay,
            )
            max_epochs = int(getattr(self.trainer, "max_epochs", 1) or 1)
            if max_epochs <= 1:
                return optimizer

            warmup_epochs = max(0, min(self.smoke_warmup_epochs, max_epochs - 1))
            if warmup_epochs == 0:
                scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
                    optimizer,
                    T_max=max(1, max_epochs),
                    eta_min=self.smoke_eta_min,
                )
            else:
                scheduler = torch.optim.lr_scheduler.SequentialLR(
                    optimizer,
                    schedulers=[
                        torch.optim.lr_scheduler.LinearLR(
                            optimizer,
                            start_factor=0.01,
                            end_factor=1.0,
                            total_iters=max(1, warmup_epochs),
                        ),
                        torch.optim.lr_scheduler.CosineAnnealingLR(
                            optimizer,
                            T_max=max(1, max_epochs - warmup_epochs),
                            eta_min=self.smoke_eta_min,
                        ),
                    ],
                    milestones=[warmup_epochs],
                )
            return {"optimizer": optimizer, "lr_scheduler": {"scheduler": scheduler, "interval": "epoch"}}

    return _SmokeLitMambaParallel(build_mamba_config(config), scaler)


def run_training(config: dict[str, Any], root: Path) -> None:
    import pytorch_lightning as pl
    from pytorch_lightning import seed_everything
    from pytorch_lightning.callbacks import LearningRateMonitor, ModelCheckpoint
    from pytorch_lightning.loggers import TensorBoardLogger
    from train_par_3D_IMLE_EE import WarmupEMACallback

    seed_everything(int(get_nested(config, "training.seed", 42)))
    train_dataset, val_dataset, scaler, collate_fn = build_datasets(config, root)
    if len(train_dataset) == 0:
        raise ValueError("Training dataset is empty after smoke limits")
    if len(val_dataset) == 0:
        raise ValueError("Validation dataset is empty after smoke limits")

    batch_size = int(get_nested(config, "training.batch_size", 1))
    num_workers = int(get_nested(config, "training.num_workers", 0))
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        collate_fn=collate_fn,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        collate_fn=collate_fn,
    )

    checkpoint_dir = required_path(config, "output.checkpoint_dir", root, must_exist=False)
    log_dir = required_path(config, "output.log_dir", root, must_exist=False)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    model = build_model(config, copy.deepcopy(scaler))
    logger = TensorBoardLogger(save_dir=str(log_dir), name=get_nested(config, "task_name", "cover_blocks"))
    callbacks = [
        ModelCheckpoint(
            monitor="val_epoch_loss",
            dirpath=str(checkpoint_dir),
            filename="mamba-smoke-{epoch:02d}-{val_epoch_loss:.4f}",
            save_top_k=1,
            mode="min",
            save_last=True,
        ),
        LearningRateMonitor(logging_interval="step"),
        WarmupEMACallback(max_value=0.9999),
    ]

    trainer = pl.Trainer(
        accelerator=get_nested(config, "training.accelerator", "gpu"),
        devices=get_nested(config, "training.devices", [0]),
        max_epochs=int(get_nested(config, "training.max_epochs", 1)),
        logger=logger,
        callbacks=callbacks,
        precision=get_nested(config, "training.precision", 32),
        accumulate_grad_batches=int(get_nested(config, "training.accumulate_grad_batches", 1)),
        gradient_clip_val=float(get_nested(config, "training.gradient_clip_val", 1.0)),
        log_every_n_steps=int(get_nested(config, "training.log_every_n_steps", 1)),
        limit_train_batches=get_nested(config, "training.limit_train_batches", 1),
        limit_val_batches=get_nested(config, "training.limit_val_batches", 1),
        check_val_every_n_epoch=int(get_nested(config, "training.check_val_every_n_epoch", 1)),
    )

    last_ckpt = checkpoint_dir / "last.ckpt"
    resume = bool(get_nested(config, "output.resume_from_last", False))
    ckpt_path = str(last_ckpt) if resume and last_ckpt.exists() else None
    print(f"[run] checkpoint dir: {checkpoint_dir}")
    print(f"[run] log dir: {log_dir}")
    trainer.fit(model, train_loader, val_loader, ckpt_path=ckpt_path)
    print(f"[run] last checkpoint expected at: {last_ckpt}")


def parse_args() -> argparse.Namespace:
    default_config = repo_root() / "repro" / "chronos_rmb" / "configs" / "train_smoke.local.yml"
    parser = argparse.ArgumentParser(description="Chronos Phase 3 local training smoke wrapper.")
    parser.add_argument("--config", type=Path, default=default_config)
    parser.add_argument("--run", action="store_true", help="Start training. Without this flag, only dry-run checks run.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = repo_root()
    set_default_env(root)
    add_policy_path(root)
    config = load_config(args.config)

    if args.run:
        run_training(config, root)
    else:
        dry_run(config, root)


if __name__ == "__main__":
    main()

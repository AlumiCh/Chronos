---
name: chronos-data-smoke
description: "Use automatically when working in this Chronos/RMBench repo on RMBench data or assets, cover_blocks, demo_clean, HDF5 splits, train/*.hdf5, test/*.hdf5, scaler_cover_blocks_ee_3d.pth, data_manifest.md, CHRONOS_DATA_ROOT, M_dataset_robotwin3D_E.py, or dataset path smoke checks. Do not use for model architecture changes, full experiment reproduction, real robot collection, or editing official RMBench source/config originals."
---

# Chronos Data Smoke

Use this skill for the RMBench data path and scaler portion of the minimal Chronos reproduction.

Before acting, read:

1. `CURRENT_DECISIONS.md`
2. `phase_plan.md`
3. `REPO_MAP.md`

Then read `references/data-contract.md` when checking downloaded assets, HDF5 structure, scaler generation, or data manifests.

Keep official `RMBench/**` code and config originals read-only unless the user explicitly authorizes a code patch.

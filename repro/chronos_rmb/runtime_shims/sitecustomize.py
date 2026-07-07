"""Runtime compatibility shims for local Chronos/RMBench reproduction wrappers."""

from __future__ import annotations

import types


def install() -> None:
    try:
        import warp as wp
    except Exception:
        return

    if hasattr(wp, "torch"):
        return

    names = (
        "device_from_torch",
        "device_to_torch",
        "dtype_from_torch",
        "dtype_to_torch",
        "from_torch",
        "to_torch",
        "stream_from_torch",
        "stream_to_torch",
    )
    available = {name: getattr(wp, name) for name in names if hasattr(wp, name)}
    if "device_from_torch" in available:
        wp.torch = types.SimpleNamespace(**available)


install()

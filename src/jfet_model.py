"""JFET transfer characteristic model (N-channel, Shockley equation).

Units convention (Lab 5):
- IDSS in mA
- VP in V (negative for N-channel, VP = VGS(off))
- VGS in V
- ID in mA
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math


@dataclass
class TransferPoint:
    vgs_v: float
    id_ma: float
    status: str


def validate_transfer_inputs(idss_ma: float, vp_v: float) -> tuple[bool, str]:
    if not math.isfinite(idss_ma) or not math.isfinite(vp_v):
        return False, "Invalid Input: IDSS and VP must be finite numbers."
    if idss_ma <= 0:
        return False, "Invalid Input: IDSS must be > 0 mA."
    if vp_v >= 0:
        return False, "Invalid Input: VP must be < 0 V for an N-channel JFET (VP = VGS(off))."
    return True, "OK"


def shockley_id_ma(idss_ma: float, vp_v: float, vgs_v: float) -> tuple[float | None, str]:
    """Compute ID in mA using Shockley equation with model checks."""
    ok, msg = validate_transfer_inputs(idss_ma, vp_v)
    if not ok:
        return None, msg
    if not math.isfinite(vgs_v):
        return None, "Invalid Input: VGS must be a finite number."
    if vgs_v > 0:
        return None, "Invalid Input: VGS > 0 V is outside this lab's N-channel JFET model scope."
    if vgs_v <= vp_v:
        return 0.0, "Cutoff"
    id_ma = idss_ma * (1 - (vgs_v / vp_v)) ** 2
    return id_ma, "Valid"


def sweep_transfer(idss_ma: float, vp_v: float, n_points: int = 41) -> list[TransferPoint]:
    ok, msg = validate_transfer_inputs(idss_ma, vp_v)
    if not ok:
        raise ValueError(msg)
    if n_points < 2:
        raise ValueError("Invalid Input: n_points must be >= 2.")

    points: list[TransferPoint] = []
    step = (0.0 - vp_v) / (n_points - 1)
    for i in range(n_points):
        vgs = vp_v + i * step
        # Clamp floating-point drift at endpoints
        if i == 0:
            vgs = vp_v
        elif i == n_points - 1:
            vgs = 0.0
        id_ma, status = shockley_id_ma(idss_ma, vp_v, vgs)
        assert id_ma is not None
        points.append(TransferPoint(vgs_v=vgs, id_ma=id_ma, status=status))
    return points


def format_transfer_table(points: list[TransferPoint]) -> str:
    lines = ["VGS (V)\tID (mA)\tStatus", "-------\t-------\t------"]
    for p in points:
        lines.append(f"{p.vgs_v:>7.3f}\t{p.id_ma:>7.4f}\t{p.status}")
    return "\n".join(lines)


def save_transfer_plot(points: list[TransferPoint], out_path: str | Path, idss_ma: float, vp_v: float) -> Path:
    try:
        import matplotlib.pyplot as plt  # type: ignore
    except Exception as e:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "matplotlib is required to save the transfer plot. Install with: py -m pip install matplotlib"
        ) from e

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    x = [p.vgs_v for p in points]
    y = [p.id_ma for p in points]

    plt.figure(figsize=(7, 4.5))
    plt.plot(x, y, marker="o", linewidth=1.5, markersize=3, label="Shockley curve")
    plt.axhline(0, color="gray", linewidth=0.8)
    plt.axvline(0, color="gray", linewidth=0.8)
    plt.title(f"N-channel JFET Transfer Characteristic (IDSS={idss_ma:g} mA, VP={vp_v:g} V)")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    return out_path

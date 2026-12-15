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
    """Save transfer plot as PNG (matplotlib) or SVG fallback when matplotlib is unavailable."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        import matplotlib.pyplot as plt  # type: ignore
    except Exception:
        # Fallback: simple SVG plot (no external deps) so the lab artifact still exists.
        if out_path.suffix.lower() != ".svg":
            out_path = out_path.with_suffix(".svg")
        return _save_transfer_plot_svg(points, out_path, idss_ma, vp_v)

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


def _save_transfer_plot_svg(points: list[TransferPoint], out_path: Path, idss_ma: float, vp_v: float) -> Path:
    width, height = 800, 500
    ml, mr, mt, mb = 80, 30, 60, 70
    pw, ph = width - ml - mr, height - mt - mb

    xs = [p.vgs_v for p in points]
    ys = [p.id_ma for p in points]
    xmin, xmax = min(xs), max(xs)  # VP .. 0 (VP is negative)
    ymin, ymax = 0.0, max(max(ys), idss_ma)
    if math.isclose(xmax, xmin):
        xmax = xmin + 1.0
    if math.isclose(ymax, ymin):
        ymax = ymin + 1.0

    def sx(x: float) -> float:
        return ml + (x - xmin) / (xmax - xmin) * pw

    def sy(y: float) -> float:
        return mt + ph - (y - ymin) / (ymax - ymin) * ph

    # gridlines/ticks
    x_ticks = [xmin + i * (xmax - xmin) / 4 for i in range(5)]
    y_ticks = [ymin + i * (ymax - ymin) / 4 for i in range(5)]

    poly = " ".join(f"{sx(p.vgs_v):.2f},{sy(p.id_ma):.2f}" for p in points)
    dots = "\n".join(
        f'<circle cx="{sx(p.vgs_v):.2f}" cy="{sy(p.id_ma):.2f}" r="2.5" fill="#07766e" />'
        for p in points
    )

    # axes/grid
    grid = []
    for xt in x_ticks:
        x = sx(xt)
        grid.append(f'<line x1="{x:.2f}" y1="{mt}" x2="{x:.2f}" y2="{mt+ph}" stroke="#d7e5ee" />')
        grid.append(f'<text x="{x:.2f}" y="{mt+ph+22}" text-anchor="middle" font-size="12">{xt:.2f}</text>')
    for yt in y_ticks:
        y = sy(yt)
        grid.append(f'<line x1="{ml}" y1="{y:.2f}" x2="{ml+pw}" y2="{y:.2f}" stroke="#d7e5ee" />')
        grid.append(f'<text x="{ml-10}" y="{y+4:.2f}" text-anchor="end" font-size="12">{yt:.2f}</text>')

    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}'>
  <style>text{{font-family:Tahoma,Arial,sans-serif;fill:#17344b}}</style>
  <rect width='100%' height='100%' fill='#fbfdff'/>
  <text x='{width/2:.1f}' y='28' text-anchor='middle' font-size='18' font-weight='700'>N-channel JFET Transfer Characteristic</text>
  <text x='{width/2:.1f}' y='48' text-anchor='middle' font-size='12'>IDSS={idss_ma:g} mA, VP={vp_v:g} V (Shockley model, VP &lt;= VGS &lt;= 0)</text>
  {''.join(grid)}
  <rect x='{ml}' y='{mt}' width='{pw}' height='{ph}' fill='none' stroke='#547087'/>
  <polyline points='{poly}' fill='none' stroke='#07766e' stroke-width='2.5'/>
  {dots}
  <line x1='{ml}' y1='{sy(0):.2f}' x2='{ml+pw}' y2='{sy(0):.2f}' stroke='#7a8ea0' stroke-dasharray='4 4'/>
  <text x='{width/2:.1f}' y='{height-20}' text-anchor='middle' font-size='14'>VGS (V)</text>
  <text x='20' y='{mt+ph/2:.1f}' transform='rotate(-90 20 {mt+ph/2:.1f})' text-anchor='middle' font-size='14'>ID (mA)</text>
  <rect x='{ml+pw-150}' y='{mt+10}' width='140' height='24' fill='#fff' stroke='#c7dae5'/>
  <line x1='{ml+pw-140}' y1='{mt+22}' x2='{ml+pw-115}' y2='{mt+22}' stroke='#07766e' stroke-width='2.5'/>
  <circle cx='{ml+pw-127}' cy='{mt+22}' r='2.5' fill='#07766e'/>
  <text x='{ml+pw-108}' y='{mt+26}' font-size='12'>Shockley curve</text>
</svg>"""
    out_path.write_text(svg, encoding="utf-8")
    return out_path

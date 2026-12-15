"""CLI entrypoint for jfet-selfbias-checker (ENG29 2121 Lab 05).

Runs:
1) Transfer characteristic sweep and plot (ID vs VGS)
2) Self-bias Q-point calculation with model validity checks

Default example values follow the lab handout (J1/J4).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from jfet_model import (
    format_transfer_table,
    save_transfer_plot,
    shockley_id_ma,
    sweep_transfer,
    validate_transfer_inputs,
)
from self_bias import format_self_bias_result, solve_self_bias


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="N-channel JFET transfer + self-bias checker (CLI)")
    p.add_argument("--idss", type=float, default=8.0, help="IDSS in mA (default: 8.0)")
    p.add_argument("--vp", type=float, default=-4.0, help="VP=VGS(off) in V, negative for N-channel (default: -4.0)")
    p.add_argument("--vdd", type=float, default=15.0, help="VDD in V for self-bias (default: 15.0)")
    p.add_argument("--rd", type=float, default=2.0, help="RD in kΩ for self-bias (default: 2.0)")
    p.add_argument("--rs", type=float, default=1.0, help="RS in kΩ for self-bias (default: 1.0)")
    p.add_argument("--points", type=int, default=41, help="Number of VGS sweep points from VP to 0 (default: 41)")
    p.add_argument("--out", default="outputs/transfer_curve.png", help="Output PNG path for transfer plot")
    p.add_argument("--show-table", action="store_true", help="Print full transfer table")
    p.add_argument("--check-vgs", type=float, default=None, help="Optional single VGS value to check (V)")
    return p.parse_args()


def main() -> int:
    import sys
    try:
        # Avoid Windows cp874 console crashes when printing unit symbols like Ω.
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = parse_args()

    print("=== jfet-selfbias-checker (N-channel JFET, DC) ===")
    print("Units: IDSS/ID in mA, VGS/VP/VDD/VDS in V, RD/RS in kΩ")
    print()
    print("Inputs:")
    print(f"  IDSS = {args.idss:g} mA")
    print(f"  VP   = {args.vp:g} V")
    print(f"  VDD  = {args.vdd:g} V")
    print(f"  RD   = {args.rd:g} kΩ")
    print(f"  RS   = {args.rs:g} kΩ")
    print()

    ok, msg = validate_transfer_inputs(args.idss, args.vp)
    if not ok:
        print(msg)
        return 1

    # Transfer
    points = sweep_transfer(args.idss, args.vp, n_points=args.points)
    print("Transfer Characteristic (Shockley): ID = IDSS * (1 - VGS/VP)^2, valid for VP <= VGS <= 0")
    print(f"Generated {len(points)} points from VGS={args.vp:g} V to 0 V")
    try:
        out_path = save_transfer_plot(points, args.out, args.idss, args.vp)
        print(f"Plot saved to: {Path(out_path)}")
    except Exception as e:
        print(f"Plot not saved: {e}")
        print("You can still use the table/results. Install matplotlib then rerun to generate PNG.")

    # Key transfer checkpoints
    for vgs_check in (0.0, args.vp, -2.0):
        if args.vp <= vgs_check <= 0.0 or abs(vgs_check - args.vp) < 1e-9:
            id_ma, status = shockley_id_ma(args.idss, args.vp, vgs_check)
            if id_ma is not None:
                print(f"  Check VGS={vgs_check:g} V -> ID={id_ma:.6g} mA ({status})")

    if args.check_vgs is not None:
        id_ma, status = shockley_id_ma(args.idss, args.vp, args.check_vgs)
        if id_ma is None:
            print(f"  Check VGS={args.check_vgs:g} V -> {status}")
        else:
            print(f"  Check VGS={args.check_vgs:g} V -> ID={id_ma:.6g} mA ({status})")

    if args.show_table:
        print()
        print(format_transfer_table(points))

    # Self-bias
    print()
    print("Self-Bias DC (VG≈0, VGS=-ID*RS, VDS=VDD-ID*(RD+RS))")
    result = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
    print(format_self_bias_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

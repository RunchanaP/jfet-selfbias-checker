"""Self-bias DC analysis for N-channel JFET.

Units convention (Lab 5):
- VDD in V
- RD, RS in kΩ
- IDSS in mA
- VP in V (negative for N-channel)
- ID in mA, VGS/VDS in V

Using mA * kΩ = V directly.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from jfet_model import validate_transfer_inputs, shockley_id_ma


@dataclass
class SelfBiasResult:
    idq_ma: float | None
    vgsq_v: float | None
    vds_v: float | None
    status: str
    reason: str

    def as_dict(self) -> dict[str, object]:
        return {
            "IDQ_mA": self.idq_ma,
            "VGSQ_V": self.vgsq_v,
            "VDS_V": self.vds_v,
            "status": self.status,
            "reason": self.reason,
        }


def validate_self_bias_inputs(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float) -> tuple[bool, str]:
    values = {
        "VDD": vdd_v,
        "RD": rd_kohm,
        "RS": rs_kohm,
        "IDSS": idss_ma,
        "VP": vp_v,
    }
    for name, val in values.items():
        if not math.isfinite(val):
            return False, f"Invalid Input: {name} must be a finite number."
    ok, msg = validate_transfer_inputs(idss_ma, vp_v)
    if not ok:
        return False, msg
    if vdd_v <= 0:
        return False, "Invalid Input: VDD must be > 0 V."
    if rd_kohm <= 0:
        return False, "Invalid Input: RD must be > 0 kΩ."
    if rs_kohm <= 0:
        return False, "Invalid Input: RS must be > 0 kΩ."
    return True, "OK"


def _shockley_at_vgs(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    id_ma, status = shockley_id_ma(idss_ma, vp_v, vgs_v)
    if id_ma is None:
        # For VGS < VP shockley_id_ma returns 0/Cutoff; for invalid it returns None.
        # Caller should only pass valid VGS.
        raise ValueError(status)
    return id_ma


def solve_self_bias(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float) -> SelfBiasResult:
    ok, msg = validate_self_bias_inputs(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)
    if not ok:
        return SelfBiasResult(None, None, None, "Invalid Input", msg)

    # Self-bias: VG ~ 0, VS = ID*RS, VGS = -ID*RS.
    # Find root of f(VGS) = ID_shockley(VGS) - (-VGS/RS) = 0 in [VP, 0].
    def f(vgs_v: float) -> float:
        id_shockley = _shockley_at_vgs(idss_ma, vp_v, vgs_v)
        id_bias = -vgs_v / rs_kohm  # mA because V/kΩ = mA
        return id_shockley - id_bias

    vgs_low = vp_v
    vgs_high = 0.0
    f_low = f(vgs_low)      # at VP, shockley gives 0, bias gives -(-VP/RS)=VP/RS? wait: f = 0 - (-VP/RS)= - (|VP|/RS) <= 0
    f_high = f(vgs_high)    # at 0, shockley gives IDSS, bias gives 0 => IDSS >= 0

    # Numerical guard
    if math.isnan(f_low) or math.isnan(f_high):
        return SelfBiasResult(None, None, None, "Warning (model not applicable)", "Could not evaluate self-bias equation.")

    root_vgs: float | None = None
    if abs(f_low) < 1e-9:
        root_vgs = vgs_low
    elif abs(f_high) < 1e-9:
        root_vgs = vgs_high
    elif f_low == 0:
        root_vgs = vgs_low
    elif f_low * f_high > 0:
        # No sign change in [VP,0]; try to detect if curve never intersects.
        root_vgs = None
    else:
        lo, hi = vgs_low, vgs_high
        for _ in range(120):
            mid = (lo + hi) / 2
            f_mid = f(mid)
            if abs(f_mid) < 1e-9 or (hi - lo) < 1e-9:
                root_vgs = mid
                break
            if f_low * f_mid <= 0:
                hi = mid
            else:
                lo = mid
                f_low = f_mid
        if root_vgs is None:
            root_vgs = (lo + hi) / 2

    if root_vgs is None or not (vp_v <= root_vgs <= 0.0):
        return SelfBiasResult(
            None,
            None,
            None,
            "Warning (model not applicable)",
            "No physical self-bias root found in range VP <= VGS <= 0 V.",
        )

    idq_ma = -root_vgs / rs_kohm
    # keep ID consistent with shockley at root (small numerical diff possible)
    idq_shockley = _shockley_at_vgs(idss_ma, vp_v, root_vgs)
    # average tiny numerical difference
    idq_ma = (idq_ma + idq_shockley) / 2
    vgsq_v = -idq_ma * rs_kohm
    vds_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    # Region/model checks
    if not (vp_v <= vgsq_v <= 0.0):
        return SelfBiasResult(
            idq_ma, vgsq_v, vds_v,
            "Warning (model not applicable)",
            "Computed VGSQ is outside physical range VP <= VGS <= 0 V.",
        )

    saturation_limit = vgsq_v - vp_v  # VDS must be >= VGS - VP
    if vds_v < saturation_limit:
        return SelfBiasResult(
            idq_ma,
            vgsq_v,
            vds_v,
            "Warning (model not applicable)",
            (
                f"VDS ({vds_v:.4g} V) < VGS-VP ({saturation_limit:.4g} V); "
                "saturation-model assumption fails. Values are not reliable as a valid Q-point."
            ),
        )

    return SelfBiasResult(
        idq_ma,
        vgsq_v,
        vds_v,
        "Valid",
        "Physical Q-point found and saturation condition satisfied (VDS >= VGS - VP).",
    )


def format_self_bias_result(result: SelfBiasResult) -> str:
    lines = ["Self-Bias Q-Point Result", "------------------------"]
    if result.idq_ma is not None:
        lines.append(f"IDQ  = {result.idq_ma:.6g} mA")
    else:
        lines.append("IDQ  = N/A")
    if result.vgsq_v is not None:
        lines.append(f"VGSQ = {result.vgsq_v:.6g} V")
    else:
        lines.append("VGSQ = N/A")
    if result.vds_v is not None:
        lines.append(f"VDS  = {result.vds_v:.6g} V")
    else:
        lines.append("VDS  = N/A")
    lines.append(f"Status: {result.status}")
    lines.append(f"Reason: {result.reason}")
    return "\n".join(lines)

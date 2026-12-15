# jfet-selfbias-checker

Python CLI tool (ENG29 2121 Lab 05) for checking N-channel JFET:
- Transfer characteristic (`ID` vs `VGS`, Shockley model)
- Self-bias DC Q-point (`IDQ`, `VGSQ`, `VDSQ`) with model-validity checks

## Requirements
- Python 3.10+ (`py --version`)
- `matplotlib` (optional, for PNG plot). If not installed, the program still works and saves an SVG plot fallback.

## Run (CLI)
Default case (same as J4 parameters):

```powershell
py src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
```

This prints transfer checks + self-bias result and saves a plot to `outputs/` (PNG if matplotlib is installed, otherwise SVG fallback).

Show full transfer table:

```powershell
py src/main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --show-table
```

Warning case (J5, low VDD):

```powershell
py src/main.py --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1
```

## Example Output (observed)
- Transfer check: `VGS=0 V -> ID=8 mA`, `VGS=-2 V -> ID=2 mA`, `VGS=-4 V -> ID=0 mA (Cutoff)`
- Self-bias J4: `IDQ=2 mA, VGSQ=-2 V, VDS=9 V, Status: Valid`
- Self-bias J5 (`VDD=6 V`): `IDQ=2 mA, VGSQ=-2 V, VDS=0 V, Status: Warning (model not applicable)` (not reliable)

## Notes / Limits
- N-channel only, uses `VP = VGS(off) < 0`
- Units are fixed to `mA, V, kΩ` (mA*kΩ = V)
- Shockley model used only for `VP <= VGS <= 0`; saturation checked by `VDS >= VGS - VP`
- If saturation fails, program shows computed values with warning (not reported as valid Q-point)

## Project structure
- `docs/ideas.md` - brainstorm and scope (before AI + AI review)
- `docs/design.md` - requirements, contract, architecture, acceptance criteria
- `docs/validation.md` - manual/reference checks and observed results
- `src/jfet_model.py` - transfer model/sweep/plot
- `src/self_bias.py` - self-bias solver + validity checks
- `src/main.py` - CLI entrypoint
- `outputs/` - generated plots/results

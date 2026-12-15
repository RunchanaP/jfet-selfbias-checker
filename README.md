# jfet-selfbias-checker

Python CLI tool (ENG29 2121 Lab 05) for checking N-channel JFET:
- Transfer characteristic (`ID` vs `VGS`, Shockley model)
- Self-bias DC Q-point (`IDQ`, `VGSQ`, `VDSQ`) with model-validity checks

## Status
Scaffold only (ideas drafted). Implementation will follow the approved design in `docs/design.md`.

## Planned run (after implementation)
```bash
python src/main.py
```

## Project structure
- `docs/ideas.md` - brainstorm and scope (before AI + AI review)
- `src/` - Python source
- `outputs/` - generated plots/results

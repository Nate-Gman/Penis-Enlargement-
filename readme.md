# PE.py — Penile-Enlargement Formulation Digital Twin

A single-file in-silico screening engine that searches **~20,000
combinational formulations** (34 real actives × 44 delivery options ×
concentration grid × traction regimens) and ranks them by predicted
tissue-mass gain under explicit safety constraints — then opens an
interactive browser so every formulation's complete recipe, PK detail,
and administration protocol is inspectable.

> **Honest framing (non-negotiable):** this is a *digital twin* — it
> computes model **bounds**, not clinical predictions.  No topical
> chemical has clinical-trial evidence for permanent enlargement;
> traction is the only evidence-backed growth trigger.  Every output
> carries a raw model bound **and** a literature-evidence-weighted
> ("non-fiction") bound; the gap between them is the fiction gap.
> Nothing here is medical advice.

## Requirements

- Python 3.12+ (developed on 3.14)
- `numpy` — **auto-installs on first run** (tries `pip install`,
  `pip install --break-system-packages`, then `uv pip install --system`)
- GUI only: `tkinter` + `matplotlib` — matplotlib auto-installs on
  launch; tkinter ships with CPython on Windows/macOS
  (`sudo apt install python3-tk` on Debian/Ubuntu)

## Quickstart

```bash
python PE.py --selftest        # 30 deterministic invariant checks
python PE.py                   # full 20k screen -> table -> GUI browser
```

That's it.  A plain run prints the screening report + the top-1000
formulations with their **100% combinational mixtures**, then opens the
interactive window (listbox → select any formula → 12 detail tabs).

## Common commands

| Command | What it does |
|---|---|
| `python PE.py` | 20k screen + top-1000 table + GUI (default on) |
| `python PE.py --no-gui` | terminal only |
| `python PE.py --no-list` | skip the top-1000 table |
| `python PE.py --list 200` | show top-N in the table |
| `python PE.py --budget 50000` | bigger random screen |
| `python PE.py --weeks 24` | longer dosing horizon |
| `python PE.py --maximize-all` | per-formula maximize on every hit (~9 min) |
| `python PE.py --maximize-all-deep 50` | deep-optimize the top 50 |
| `python PE.py --maximize --longterm 3` | absolute max + 3-yr projection |
| `python PE.py --export out.csv --full` | complete CSV incl. literature notes |
| `python PE.py --export-all --export all.csv` | all ~19k rows |
| `python PE.py --dossier d.txt --detail 100` | 100 per-formula dossiers |
| `python PE.py --detail 10` | top-10 dossiers to console |

## The GUI browser (12 tabs)

Growth Trajectory · Tissue Compartments (SMC/collagen/elastin) ·
Pathway Occupancy · Ingredient Mix · **PK / Delivery Detail** (mass
balance + per-active breakdown + **how-to-administer** instructions:
occlusive condom reservoir / absorptive sleeve / microneedle / stacked
protocols) · Long-term Projection · Overview scatter (hover tooltips +
click-to-select) · Formulation Detail · **Full Recipe (100%)** ·
Comparison Table (all ~19k rows) · Correlation Matrix · All-Dossiers.

## Safety model

Every formulation is vetoed before ranking: per-active systemic dose vs
a NOEL-derived cap, a 0–1 irritation score (fail ≥ 0.65), a hard
blacklist (e.g. the lathyrogen BAPN), and an implausibility flag above
the +15% single-cycle plausibility ceiling.  Kitchen-sink enhancer
stacks self-destruct on irritation — the model rejects them itself.

## Files

- `PE.py` — the entire model, screen, optimizer, and GUI (~3,900 lines)
- `overview.md` — what it does and how the pipeline is organized
- `howitworks.md` — the math/physics of every model layer
- `AGENTS.md` — contributor notes: verified commands, perf invariants,
  non-fiction discipline
- `goal.md` — the original project brief

## License / disclaimer

Research/educational simulation.  Not a drug-development tool, not a
prescription, not medical advice.  Do not formulate or apply any of
these mixtures to a human.

# Overview — what PE.py does and how it's organized

`PE.py` is a computational "digital twin" for transdermal penile
enlargement: given a huge space of candidate formulations, it simulates
each one's delivery into the corpus cavernosum, converts tissue exposure
into a mechanistic growth drive, integrates tissue-mass change over a
dosing horizon, vets safety, and ranks the survivors.

## The pipeline (one pass over ~20,000 formulas)

```
generate_formulations(seed, budget)
        │  34 actives × 44 delivery options × conc grid × traction
        ▼
score_formulation(items, enhancer, weeks)
        │  per formula:
        │   1. simulate_reservoir   – finite-dose occlusive reservoir +
        │                             5-layer Fick transport → target µmol,
        │                             systemic escape, reservoir left
        │   2. simulate_growth      – receptor occupancy → mechanism vector
        │                             → weekly Euler tissue integration
        │                             (SMC / collagen-I / elastin, logistic
        │                             carrying-capacity bound, +35% cap)
        │   3. irritation_score     – 0..1, veto ≥ 0.65
        │   4. systemic NOEL check  – per-active safe daily exposure
        ▼
results sorted by efficacy (raw gain + evidence-weighted gain)
        │
        ├─ print top-1000 table (100% complete mixtures, untruncated)
        ├─ optional maximize_all / maximize / longterm passes
        ├─ optional --export CSV / --dossier TXT
        └─ launch_gui → 12-tab interactive browser
```

## The formulation space

- **34 real actives**, each with MW, logP, pKa, protein binding, plasma
  half-life, tissue half-life, NOEL, evidence grade, literature note,
  and one of 9 mechanism classes: `pde5`, `no_cgmp`, `camp` (PGE1,
  papaverine, forskolin — deliberately routed to cAMP, **not** NO-cGMP),
  `vegf`, `fgf`, `igf`, `katp`, `androgen`, `ecm`.
- **44 delivery options** = 9 single enhancers (none/occlusion, oleic
  acid, DMSO 30%, ethanol 40%, iontophoresis, sonophoresis, liposomal,
  nanoemulsion, microneedle-500 µm) + **35 cumulative stacks** (all pairs
  + curated multis).  Stacking accumulates flux with diminishing returns
  while irritation sums and systemic escape unions — so `stack:ALL8`
  always fails and mild/device stacks win (~¾ of the top-500).
- **Traction regimens** (N × h/day) — the only component class with real
  clinical evidence; modeled as a mechanotransduction drive added to the
  chemical signal, with a capped remodeling-window synergy when chemical
  and mechanical drives coincide.

## Two rankings, always side by side

| Column | Meaning |
|---|---|
| `gain_pct` | raw model bound — what the physics produces |
| `evi_gain_pct` | evidence-weighted bound — discounted by each active's literature grade |

Raw without evi is never printed.  The gap *is* the honesty layer.

## Key constants (all in the SPEC block at the top of PE.py)

- `MAX_PLAUSIBLE_GAIN_PCT = 15` — single-cycle plausibility ceiling;
  above it a result is flagged `implausible` (still shown, labelled
  "model bound").
- `CARRY_PCT_MAX = 35` / `CARRY_PCT_LT_MAX = 300` — logistic carrying
  capacity: +35% per cycle, rising toward ×3 only under multi-year
  progressive-traction schedules.
- `G_VEC_CEILING` — caps the growth-drive vector so nothing diverges.
- `IRRITATION_FAIL_SCORE = 0.65` — irritation veto.

## Verified performance

- `--selftest`: **30/30** deterministic invariants (no RNG) — covers
  delivery physics, mechanism routing, synergy, safety vetoes,
  optimizer monotonicity, and stacking math.
- Full 20k screen in **~8 s** (reservoir PK is concentration-linear, so
  it runs once per active×enhancer at unit dose and scales).
- GUI reaches the window in **~5 s** at full ~19.5k scale (vectorized
  scatter, lazy dossier fill).

## Design rule

Every number the program emits is either a measured model output or a
labelled bound.  Anything that would look like a medical claim is
paired with its evidence weight and the "not medical advice" caveat —
see `goal.md` and the *Non-fiction discipline* section of `AGENTS.md`.

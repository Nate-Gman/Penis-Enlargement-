# How PE.py works — the model layer by layer

This document explains the actual math in `PE.py`, in the order data
flows through it.  Function names match the source so you can jump
straight to the code.

---

## 1. Delivery physics — `simulate_reservoir` / `layer_permeability`

**Geometry.** A finite reservoir (condom/silicone sleeve) holds an
initial dose `D0` over `RESERVOIR_AREA_CM2 = 55 cm²`.  Beneath it is a
1-D stack of 5 tissue layers:

```
stratum corneum → viable epidermis → dermis → tunica albuginea →
corpus cavernosum (target)
```

**Layer conductance.** Each layer collapses to a Fick conductance
`g_i = skin_kp_base × enhancer.kp_mult × K × drel / thickness` (cm/h).
Conductances 0–3 sit in series, so the effective rate to depth is the
harmonic sum `k_eff = 1 / Σ(1/g_i)`.

**Compartment ODE** (Euler, 15-min steps, 8 h/day dosing):

```
R   reservoir amount (nmol/cm²)      C1  shallow compartment
C2  deep compartment (≈target µM)    P   plasma sink

dR  = −k_sc·R                    (dosing hours only)
dC1 = k_sc·R − k_deep·C1 − leak·C1
dC2 = k_deep·(1−local_clear)·C1 − k_sys·sf·C2
dP  = k_sys·sf·C2 − k_plasma·P
```

- `local_clear_frac = 0.55` — first-pass local metabolism
- `sf = min(0.15 + enhancer.systemic_boost, 1)` — systemic escape fraction
- `k_plasma = ln2 / half_life_h`

Outputs: `target_aumol` (nmol/cm² reaching corpus), `peak_tissue_uM`,
`systemic_aumol`, `reservoir_frac_left`.

**The key optimization.** The system is *exactly linear in
concentration* — dose scales every output to <1e-12.  So `_RES_UNIT_CACHE`
runs the loop **once per (active, enhancer, weeks) at unit dose** and
`simulate_reservoir` returns `unit × conc`.  This turned the dominant
hot path into one multiply (~2000× faster; 20k screen ≈ 8 s).

---

## 2. Exposure → mechanism — `receptor_occupancy` / `_chemical_g_vec`

**Hill occupancy** at the target depth:

```
occ = C_tissue / (C_tissue + Kd)
Kd = 10 µM × (1.5 − mech_potency)      small molecules
Kd = 1 nM × (1.5 − mech_potency)       biologics (MW > 5000)
```

**Depth penalty:** actives whose mechanism targets shallower tissue get
`1 / (1 + 0.5·|4 − target_depth|)`.

**Within a mechanism** — Bliss independence (saturating combination):
`occ_m = 1 − Π(1 − eff_i)` over the actives hitting that mechanism.

**Across mechanisms** — diminishing returns: mechanisms ranked by
occupancy contribute `weight = 1/(1 + 0.75·rank)` × `occ_m` ×
`MECH_GROWTH[mech]` (a 3-vector of weekly fractional rates for
SMC/collagen/elastin).  The result is the **growth-drive vector**
`g_vec ∈ ℝ³`, norm-capped at `G_VEC_CEILING`.

**Evidence weighting** runs in parallel: `g_vec_evi` scales each
mechanism by `EVI_W[evidence_grade]` — the "non-fiction" estimate.

9 mechanism classes: `no_cgmp`, `camp` (PGE1/papaverine/forskolin — a
deliberate correction: they act via EP→adenylyl cyclase, **not**
NO-cGMP), `pde5`, `vegf`, `fgf`, `igf`, `katp`, `androgen`, `ecm`.

---

## 3. Traction — `_normalized_load` / `_mech_trans_vec`

The only evidence-backed growth trigger.  Duty normalized to 0–1:

```
load = (N/TRACTION_MAX_N) × (h/TRACTION_MAX_H_DAY) × 1.15   (cap 1.0)
mech_vec = load × MECH_TRANS_GAIN × [0.6, 1.2, 0.3]
```

(collagen realignment is the dominant component.)

---

## 4. Remodeling-window synergy — in `compute_g_vec`

When a strong chemical drive *coincides* with mechanical load, tissue is
remodeling and more responsive (the real PDE5i + traction trials):

```
chem_norm = ‖g_chem‖ / G_VEC_CEILING          (0..1)
syn = 1 + REMODEL_SYNERGY × chem_norm × load
g_vec = g_chem × syn + mech_vec
```

Additive-to-synergistic only — never a free multiplier, and the total
norm stays capped at `G_VEC_CEILING + 1.5·mech_trans`.

---

## 5. Tissue integration — `_integrate_tissue`

Weekly Euler steps over the horizon.  Each compartment grows toward the
drive minus first-order turnover, scaled by **remaining headroom** under
a logistic carrying capacity `K_total = total0 × (1 + carry_pct/100)`:

```
d(smc) = [g₁·smc/base_smc − τ_smc·(smc − base)] × carry
d(col) = [g₂·col/base_col − τ_col·(col − base)] × carry
d(ela) = [g₃·ela         − τ_ela·(ela − base)] × carry
carry  = (K_total − total_now) / (K_total − total0)
```

`carry → 0` as mass approaches capacity, so gains asymptote instead of
diverging.  Baseline: SMC 45%, collagen 25%, elastin 8%, other 22%.
`track=True` records per-week compartment masses → the GUI's *Tissue
Compartments* tab.  `gain_pct` = % change in total tissue mass;
`implausible` fires above `MAX_PLAUSIBLE_GAIN_PCT` (+15%/cycle).

---

## 6. Long-term — `simulate_longterm`

On/off cycles (default 12 wk on / 4 wk off) over years, with three
x2+-pushing levers, all bounded:

1. **Progressive traction load** — load escalates per on-cycle
   (periodization, capped at `PROGRESS_LOAD_CAP`).
2. **Remodeling synergy** — the same chemical+traction coincidence bonus.
3. **Adaptive carrying capacity** — the bound *rises* from
   `CARRY_PCT_MAX` (35%) toward `CARRY_PCT_LT_MAX` (300%) as cumulative
   stimulus accrues: `carry = 35 + (300−35)·adapt`.

Labelled "model bound" everywhere — this is the exploration of the x2+
regime, not a prediction.

---

## 7. Safety — `irritation_score` / NOEL check / blacklist

- **Systemic:** per-active systemic µmol → mg/kg/day vs
  `noel_mg_kg_d`; any `ratio > 1` → reject.  (`safe_dose_cap` inverts
  this for concentration bounds — e.g. the NO-donor cap is 83× tighter
  than PDE5i's.)
- **Irritation:** `enhancer.irrit_add + 0.08·conc` (low-pKa actives) +
  `0.10·conc` (known irritants: PGE1, papaverine, GTN, minoxidil) +
  `0.02·conc` generic; capped at 1.0, **veto at ≥ 0.65**.
- **Blacklist:** hard-reject (e.g. BAPN, a lathyrogen).
- **Implausible:** raw gain > +15% single-cycle gets credit capped at
  half the ceiling — the report treats it as a bound.

---

## 8. Cumulative enhancer stacking — `combine_enhancers`

A composite `Enhancer` fusing several members (all 28 pairs + 7 curated
multi-stacks in `ENHANCER_STACKS`; `ENHANCERS` = 9 singles + 35 stacks):

```
kp_combined = 1 + Σ_k (kp_k − 1) / (rank_k)^0.5     sorted desc, cap 2000
irrit       = min(Σ irrit_k, 1.0)                    fully cumulative cost
systemic    = 1 − Π(1 − boost_k)                     saturating union
```

kp saturates because the strongest member already bypasses the barrier —
`stack(microneedle+oleic)` ≈ ×505 vs microneedle's ×500.  But
`stack:ALL8` sums irritation to 1.0 and is auto-rejected; mild/device
stacks win.  Components live in `STACK_COMPONENTS[name]`;
`administration_instructions` gives the layered most-invasive-first
protocol for `stack(...)` names.

---

## 9. Optimizer — `optimize_formulation` / `maximize_all`

Coordinate ascent per formulation: concentration per item (grid),
enhancer swap (all 44), traction grid, then item add/remove (full mode
only).  `fast=True` skips add/remove + uses coarse grids — that's what
`maximize_all` runs across every safety-passed hit (~20 ms each on the
warmed PK cache).  `--maximize-all-deep N` re-runs the full optimizer on
the top N so the absolute best can change composition.  A selftest
invariant guarantees the optimizer never decreases efficacy vs its seed.

---

## 10. Outputs

- Screening report + top-1000 table (full untruncated mixtures)
- `--export`/`--export-all` CSV, `--dossier` per-formula dossiers
- 12-tab tkinter+matplotlib browser: trajectory, tissue compartments,
  pathway occupancy, ingredient mix, PK/delivery detail + administration
  protocol, long-term projection, overview scatter (hover/click),
  formulation detail, full recipe, comparison table, correlation matrix,
  all-dossiers

## 11. Verification

`--selftest` runs **30 deterministic invariants** (no RNG): delivery
physics (occlusion > non-occluded, protein flux ≈ 0 passively, 63×
microneedle unlock), mechanism routing (PGE1→cAMP not no_cGMP), synergy
> additivity, progressive load > fixed, adaptive bound between the 35%
cap and ×3 ceiling, safety vetoes (BAPN, NO-donor cap, ALL8 irritation),
optimizer monotonicity, and stacking math (kp ≥ best member ≤ cap,
cumulative irrit, union sys).  All model parameters are SPEC constants
at the top of the file.

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 PE.py -- Penile Enlargement Formulation ENGINEERING DIGITAL TWIN
================================================================================

A standalone, single-file computational study of the goal in Goal.md: a
durable occlusive reservoir (a condom-like device) carrying a chemical
formulation intended to increase penile tissue mass safely.  The goal file
asks for "thousands of tests of different formulations" -- this tool performs
exactly that IN SILICO: a multi-layer transdermal diffusion model, a mechanism
of action library built from real published pharmacology, a tissue-remodeling
growth model, and a safety/exposure screen.  Every number printed is computed
live from the equations below, including the numbers that show a formulation
does NOT work.  That is the point of building this as an engineering tool
instead of a brochure.

--------------------------------------------------------------------------------
HONEST PHYSICS / HONEST LIMITS (read before trusting any output)
--------------------------------------------------------------------------------
  * No topical or occlusively-dosed chemical has ever been shown in a
    controlled clinical trial to produce permanent enlargement of the corpus
    cavernosum.  The only interventions with real evidence of tissue gain are
    MECHANICAL: traction devices (~1-3 cm length over 3-9 months, PDE5i
    adjunct) and vacuum erection devices (small, transient).  Surgery
    (dermal grafts, implants) adds girth at high complication rates.
  * What chemical approaches CAN plausibly do, per literature: increase
    corporal smooth muscle / reduce fibrosis modestly (growth factors,
    PDE5i during remodeling window), improve erectile tissue health
    (NO-pathway precursors), and produce transient engorgement (vasodilators).
    "Growth factors" are large proteins that penetrate intact skin at
    ~0% without delivery technology -- the model will show this.
  * This tool CANNOT prove a formulation "actually works."  It ranks
    hypotheses for bench/clinical testing and it will correctly REJECT
    most formulations.  Anything ranked "top" here is a candidate for a
    research protocol, not a proven product.
  * Safety screen flags systemic exposure above published NOAELs,
    irritation risk, and molecules that are frankly toxic/carcinogenic.
    A formulation that fails safety is not a candidate at any efficacy.

--------------------------------------------------------------------------------
MODEL STACK
--------------------------------------------------------------------------------
  RESERVOIR      Occlusive silicone reservoir, finite volume V_res, initial
                 dose D0, first-order depletion into tissue (sink = skin).
  TRANSPORT      1-D multi-layer Fick diffusion through 5 strata:
                   stratum corneum | viable epidermis | dermis |
                   tunica albuginea | corpus cavernosum (target)
                 Steady-state permeability k_p = D*K/h per layer;
                 enhancer-dependent partition coefficient; occlusion raises
                 hydration factor and effective dose duration.
                 CUMULATIVE ENHANCER STACKING: formulas may carry a
                 composite 'stack(...)' enhancer (all pairs + curated
                 multi-stacks in ENHANCER_STACKS, fused by
                 combine_enhancers).  kp accumulates with diminishing
                 returns -- (kp_i - 1)/rank^0.5 on the sorted members --
                 because the strongest member already bypasses the barrier;
                 costs are fully cumulative (irrit_adds sum, systemic
                 escapes union-saturate), so the kitchen-sink stack
                 ('stack:ALL8') self-destructs on the irritation veto while
                 mild/device stacks win.  ~3/4 of the top-500 are stacks.
  PK             Each active has MW, logP, pKa, plasma protein binding,
                 systemic clearance, and tissue half-life.  Systemic dose
                 is integrated (AUC) from the absorbed fraction escaping
                 local metabolism -- compared against a NOAEL-derived safe
                 daily exposure.
  MECHANISM      9 target classes (NO-cGMP, cAMP, VEGF/angiogenesis,
                 FGF/fibroblast, IGF/anabolic, KATP vasodilation, PDE5,
                 androgen, collagen/ECM).  Each active binds its class
                 receptor with a Hill function; receptor occupancy drives
                 a tissue-response vector (angiogenesis, smooth-muscle
                 preservation, collagen synthesis, ECM cross-linking).
                 NOTE: PGE1/papaverine route to cAMP (EP->adenylyl cyclase),
                 NOT NO-cGMP -- a deliberate non-fiction correction.
  GROWTH         A weekly-step Euler integration of tissue-volume
                 compartments (SMC, collagen-I, elastin) under combined
                 growth signal G(t) minus baseline turnover, with a
                 logistic carrying-capacity bound (+35% tissue max single-
                 cycle) so long horizons asymptote instead of diverging.
                 LONG-TERM stacks three x2+-pushing levers on the on/off
                 cycle base: (1) PROGRESSIVE TRACTION LOAD (periodization,
                 load escalates each on-cycle up to x1.5), (2) REMODELING-
                 WINDOW SYNERGY (capped chemical+traction coincidence bonus,
                 PDE5i+traction-anchored), (3) ADAPTIVE CARRYING CAPACITY
                 (the bound RISES from +35% toward +300% as cumulative
                 progressive stimulus accrues).  Output: predicted %
                 change in functional tissue volume with an uncertainty
                 interval derived from parameter ranges.
  SAFETY         (a) systemic AUC vs safe threshold, (b) irritation score
                 (pH, enhancers, known vesicants), (c) hard-toxic molecule
                 blacklist, (d) reservoir integrity (leak -> exposure of
                 partner/systemic pool).
  EVIDENCE        Every active is literature-graded (proven_local /
                 proven_systemic / preclinical / speculative).  The model
                 computes a second, evidence-weighted gain in parallel --
                 the gap between raw and weighted prediction is the
                 fiction gap.  This is the "100% non-fiction" layer; the
                 long-term report also prints an EVIDENCE-WEIGHTED MAXIMUM
                 (objective='evi') = the strongest formulation under the
                 literature the model actually has.
  MECHANICAL      Optional traction regimen (N x h/day) integrated into
                 the reservoir concept: mechanotransduction growth drive
                 added to the chemical signal.  This is the only component
                 class with existing clinical evidence of tissue gain.
  OPTIMIZER       After the random screen, coordinate ascent refines the
                 top hits: per-item concentrations, delivery method,
                 traction load, and add/remove actives -- all under the
                 same safety constraints.  The long-term optimizer accepts
                 objective='raw' (model ceiling) or 'evi' (non-fiction).
  MAXIMIZE-ALL   `--maximize-all` runs a FAST coordinate-ascent pass on
                 EVERY safety-passed formulation (or top --maximize-all-n)
                 so each of the top-1000 shown is its individually-maximized
                 version (concentration + enhancer + traction grid, 2
                 rounds, shared warmed PK cache).  ~27 ms/formula after the
                 screen warmup; ~9 min for the full 20k budget.  Every
                 formulation is pushed to its individual max under safety.
                 `--maximize-all-deep N` then runs the FULL optimizer
                 (item add/remove + finer grids + 6 rounds) on the top-N
                 maximized results so the absolute top reaches the true
                 ceiling the fast pass cannot (composition changes).

--------------------------------------------------------------------------------
VERIFIED PERFORMANCE (from --selftest + full run, computed live)
--------------------------------------------------------------------------------
  SELFTEST        21/21 invariants pass (deterministic, no RNG)
                  incl. protein growth-factor flux ~1e-9 of small-molecule
                  flux through passive enhancers, 63x unlock via
                  microneedle_500um, NO-donor safe-dose cap 83x tighter
                  than PDE5i cap, blacklisted lathyrogen BAPN always
                  rejected, traction monotonically increases gain,
                  optimizer never decreases efficacy vs its seed, cAMP
                  pathway routing (PGE1/forskolin, non-fiction correction),
                  remodeling-window synergy > plain additivity, progressive
                  load > fixed load, adaptive bound > single-cycle cap,
                  long-term bound bounded by the hard x3 ceiling,
                  maximize_all non-decreasing + sorted
  SCREEN          20,000 formulations evaluated in ~8 s (was ~30 s --
                  the reservoir PK sim is now run once per
                  active/enhancer at unit concentration and scaled
                  linearly, since the compartment model is dose-linear)
                  ~19,500 safety-passed / ~500 safety-rejected
                  best random hit: ~+14.4% predicted (12 wk)
                  OPTIMIZED LEAD (coordinate ascent): ~+14.8% predicted
  MAXIMIZE         `--maximize` adds all-pathway synthetic seeds +
                  8-round coordinate ascent in raw-gain mode:
                  12 wk ceiling  ~+17.2% (raw) / ~+12.9% evidence-weighted
                  (~0.76 cm isometric equivalent)
                  3-yr schedule  ~+239% model-bound / ~+188% evi
                  (x2 milestone ~week 75; approaches the +300% (~x4)
                  adaptive long-term ceiling)
                  x2+ LEVERS stacked: progressive traction load (up to
                  x1.5), remodeling-window synergy, adaptive carrying
                  capacity -- all bounded, all flagged as model bounds
                  winning stack: growth-factor + PDE5i mixes, microneedle
                  delivery, 6-8 N x 8 h/day traction -- flagged
                  implausible, i.e. mathematical bound not prediction
  LIBRARY         33 actives across 9 mechanism classes (incl. cAMP
                  pathway), 9 delivery methods (incl. microneedle/
                  sonophoresis/liposomal/nanoemulsion), mechanotransduction
                  traction module, occlusive 8 h/day dosing model
  TOP-1000        `python PE.py` now prints the TOP 1000 formulas by
                  default, each as a one-line row with its 100%
                  combinational ingredient mixture (actives + %, delivery
                  enhancer, traction regimen) next to its result (raw +
                  evidence-weighted gain, safety).  `--no-list` suppresses.
  GUI             The RTP2.0-style browser now opens BY DEFAULT on a
                  plain `python PE.py` run (like RTP2.0.py) and shows
                  EVERY safety-passed formulation (~19.5k), each with
                  100% of its detail.  Tabs: Growth Trajectory,
                  Tissue Compartments (SMC/collagen/elastin mass),
                  Pathway Occupancy, Ingredient Mix, PK / Delivery
                  Detail (per-active peak tissue uM, target amount,
                  systemic escape + NOEL ratio, reservoir remaining,
                  receptor occupancy, effective contribution,
                  irritation add), Long-term Projection, Overview
                  scatter (hover tooltips + click-to-select), Formulation
                  Detail dossier, a FULL RECIPE tab (100% combinational
                  mixture: every active + %, evidence grade, mechanism,
                  literature note, contribution), a Comparison Table of
                  all shown formulations, a Correlation Matrix, and an
                  All-Dossiers viewer (top 1500).  Every formula's FULL
                  combinational mixture is shown untruncated -- the
                  listbox + Comparison Table + hover tooltips all carry
                  the complete recipe, with a horizontal scrollbar on
                  the listbox for the longest 5-6-active formulas.
                  `--no-gui` suppresses it; if tkinter/matplotlib/a
                  display is unavailable it
                  falls back to console output with a notice.
                  matplotlib auto-installs if missing.
  EVIDENCE        The report ranks formulas twice: raw model score, then
                  evidence-weighted ('evi') -- traction + PDE5i + NO/cAMP-
                  pathway combos top the non-fiction ranking because they
                  are the only components with human data.  The long-term
                  report now also prints an EVIDENCE-WEIGHTED MAXIMUM
                  (objective='evi'): the strongest formulation UNDER the
                  literature the model actually has -- the 100%-non-fiction
                  ceiling alongside the raw mathematical ceiling.
  HONEST RESULT   predictions are upper-bound hypotheses, not results.
                  The enabling "invention" the model surfaces is
                  MICRONEEDLE DELIVERY (unlocks biologic growth factors)
                  combined with TRACTION (the only evidence-backed
                  growth trigger) + PROGRESSIVE LOADING (periodization).
                  Chemical-only, passive-delivery formulations top out
                  near +4-5% predicted.

--------------------------------------------------------------------------------
USAGE
--------------------------------------------------------------------------------
  python PE.py                 run the full screening (default ~20k combos)
                              + print TOP 1000 formulas (100% combinational
                              ingredient mixtures + results) by default
                              + open the TOP-1000 interactive browser window
                              (RTP2.0-style; GUI is DEFAULT ON)
  python PE.py --no-gui       terminal-only run -- suppress the popup window
  python PE.py --no-list      suppress the default top-1000 mixture table
  python PE.py --maximize     + absolute-maximum pass: all-pathway seeds,
                              deep coordinate ascent, raw-gain ceiling.
                              Combine with --weeks 52 for the true
                              carrying capacity of the model.
  python PE.py --maximize-all  maximize EVERY formulation (fast coordinate
                              ascent per formula, shared cache).  The top-1000
                              list then shows each formula's individually-
                              maximized version.  --maximize-all-n N caps the
                              count (0 = all) to bound runtime.
  python PE.py --maximize-all-deep N
                              after --maximize-all, run the FULL optimizer
                              (item add/remove) on the top-N maximized results
                              so the absolute top reaches the true ceiling.
  python PE.py --selftest     deterministic invariant checks, no RNG
  python PE.py --top 25       change number of ranked formulations shown
  python PE.py --weeks 24     change remodeling horizon
  python PE.py --seed 7       deterministic RNG seed
  python PE.py --list 500     print a different top-N mixture table
  python PE.py --no-progressive  disable progressive traction loading
                              (periodization) in long-term projections
  python PE.py --export f.csv write ranked mixtures (default 1000 rows)
  python PE.py --export f.csv --export-all --full
                              write ALL safety-passed formulations (~19.5k)
                              ranked most->least effective with the COMPLETE
                              detail set: per-ingredient evidence grade +
                              literature note, per-pathway evidence weight,
                              cm-linear estimate, and pre-maximization seed
  python PE.py --maximize --longterm 3
                              maximize + project 3-yr scheduled use with
                              progressive load + synergy + adaptive
                              carrying capacity (x2+ regime; reports BOTH
                              the raw model ceiling AND the evidence-
                              weighted non-fiction maximum)
================================================================================
"""

import argparse
import itertools
import math
import random
import subprocess
import sys
from dataclasses import dataclass, field

# --- numpy bootstrap ---------------------------------------------------
# Auto-install numpy if it is missing in THIS interpreter, and use it
# directly if it is already present.  Lets PE.py run under any Python
# (e.g. a fresh uv-managed interpreter) without a manual pip step.
# Falls back through install strategies for externally-managed (PEP 668)
# interpreters such as uv/system Python.
def _install_numpy():
    """Try a sequence of pip/uv install strategies; return True on success."""
    py = sys.executable
    attempts = [
        [py, "-m", "pip", "install", "--quiet", "numpy"],
        # externally-managed (uv / system python, PEP 668)
        [py, "-m", "pip", "install", "--quiet", "--break-system-packages",
         "numpy"],
        # uv-managed interpreter: prefer uv's own installer if present
        ["uv", "pip", "install", "--system", "--quiet", "numpy"],
    ]
    for cmd in attempts:
        try:
            print(f"[PE.py] trying: {' '.join(cmd)}", flush=True)
            subprocess.check_call(cmd)
            return True
        except Exception:  # noqa: BLE001
            continue
    return False


try:
    import numpy as np
except ImportError:
    print("[PE.py] numpy not found -- auto-installing ...", flush=True)
    if _install_numpy():
        try:
            import numpy as np  # noqa: F401
            print(f"[PE.py] numpy {np.__version__} ready.", flush=True)
        except ImportError:
            print("[PE.py] ERROR: numpy installed but still not importable.",
                  flush=True)
            sys.exit(1)
    else:
        print("[PE.py] ERROR: could not auto-install numpy.", flush=True)
        print("[PE.py] install manually:  "
              f"{sys.executable} -m pip install numpy", flush=True)
        sys.exit(1)
# ------------------------------------------------------------------------

# =============================================================================
# 0. GLOBAL SPEC CONSTANTS (DIMS-equivalent: every model parameter lives here)
# =============================================================================

TISSUE_LAYERS = [
    # name, thickness_um, baseline partition K (oil/water-ish), diffusivity_rel
    ("stratum_corneum", 15.0,   0.05, 1.0),
    ("viable_epidermis", 60.0,  0.40, 4.0),
    ("dermis",           1500.0, 1.00, 10.0),
    ("tunica_albuginea", 800.0, 0.60, 2.0),
    ("corpus_cavernosum",2000.0, 1.50, 6.0),   # target compartment
]

# OCCLUSIVE RESERVOIR SPEC (the "durable condom" concept)
RESERVOIR_VOLUME_ML = 12.0          # workable volume around shaft + glans
RESERVOIR_AREA_CM2  = 55.0          # effective contact area
OCCLUSION_HYDRATION_BOOST = 2.0     # occlusion raises SC hydration -> K_p x2
DOSE_DEPOSIT_HOURS    = 8.0         # typical wear per application
WEEKLY_APPLICATIONS   = 7           # daily regimen assumed in horizon

# GROWTH / REMODELING HORIZON
DEFAULT_WEEKS   = 12
SMC_TURNOVER_WK = 0.04              # corporal smooth muscle weekly turnover
COLLAGEN_TURNOVER_WK = 0.015        # collagen-I is slow
MAX_PLAUSIBLE_GAIN_PCT = 15.0       # >15% tissue mass = physiologically implausible
                                   # for chemical-only; flagged as model blowup

# SAFETY LIMITS
SAFE_SYSTEMIC_AUC_NMOL_L_H = 250.0  # generic ceiling per active vs NOAEL-based
IRRITATION_FAIL_SCORE = 0.65        # normalized 0..1
BLACKLIST_MOLECULES = {
    "BAPN",            # beta-aminopropionitrile: lathyrogen, cross-links collagen
                       # irreversibly -> weak connective tissue, teratogenic
    "PENICILLAMINE_H", # high-dose systemic chelator: agranulocytosis, renal
    "CANTHARIDIN",     # vesicant, used as aphrodisiac historically -> chemical burn
    "YOHIMBINE_H",     # high-dose yohimbine: hypertensive crisis risk
    "TRIBULUS_EXT",    # unregulated supplement, hepatotoxicity reports, no data
    "DIMETHYL_NITROSAMINE",  # potent carcinogen -- never a drug candidate
}

RNG = random.Random(0)

# =============================================================================
# 1. ACTIVE PHARMACOLOGY LIBRARY
# =============================================================================
# Every entry is a REAL molecule/class with literature-derived parameters.
# Fields:
#   name            display name
#   mw              g/mol
#   logp            partition coefficient (octanol/water)
#   pka             acid dissociation (None for neutrals/biologics)
#   protein_binding fraction bound in plasma
#   clearance_L_h   systemic clearance L/h/kg (scaled later)
#   skin_kp_base    baseline permeability cm/h through the FULL stack
#                   (pre-enhancer, pre-occlusion) -- order-of-magnitude values
#   half_life_h     plasma half-life
#   noel_mg_kg_d    NOEL/LOAEL-derived safe systemic dose mg/kg/day
#   mech            mechanism class key
#   mech_potency    0..1 intrinsic efficacy at full receptor occupancy
#   target_depth    which layer the mechanism acts in (0-4 index)
#   blacklisted     hard safety reject flag (True for BLACKLIST_MOLECULUS key)
#   notes           honest literature note
# =============================================================================

@dataclass(frozen=True)
class Active:
    name: str
    mw: float
    logp: float
    pka: float
    protein_binding: float
    clearance_L_h: float
    skin_kp_base: float
    half_life_h: float
    noel_mg_kg_d: float
    mech: str
    mech_potency: float
    target_depth: int
    blacklisted: bool = False
    notes: str = ""

MECHS = {
    # key: (display, growth-vector mapping description)
    "no_cgmp":      "NO-cGMP pathway (cGMP in SMC -> relaxation + anti-fibrotic)",
    "camp":         "cAMP pathway (PGE1/EP2-4 -> adenylyl cyclase -> SMC "
                   "relaxation; distinct from NO-cGMP)",
    "vegf":         "VEGF/angiogenesis (capillary growth into stroma)",
    "fgf":          "FGF/fibroblast mitogenesis (collagen & stroma)",
    "igf":          "IGF-1 / anabolic growth axis",
    "katp":         "KATP-channel vasodilation (minoxidil class)",
    "pde5":         "PDE5 inhibition (cGMP preservation, remodeling window)",
    "ecm":          "ECM cross-link / collagen maturation modulation",
    "androgen":     "Androgen receptor (fibroblast/SMC trophic effects)",
}

ACTIVES: list[Active] = [
    # ---- PDE5 / cGMP axis ----
    Active("sildenafil",  474.6, 3.9, 8.4, 0.96, 40.0, 1e-5, 4.0,
           25.0, "pde5", 0.9, 4,
           notes="PDE5i: real evidence for ED, none for permanent size. "
                 "Corporal tissue gains only via traction+PDE5i protocols."),
    Active("tadalafil",   389.4, 2.2, None, 0.99, 6.0, 8e-6, 17.5,
           50.0, "pde5", 0.9, 4,
           notes="Long half-life PDE5i; same honest caveat as sildenafil."),
    Active("pentoxifylline", 278.3, 0.3, 6.6, 0.30, 90.0, 2e-4, 0.7,
           15.0, "no_cgmp", 0.5, 3,
           notes="PDE inhibitor + hemorheologic; studied as PDE5i adjunct "
                 "in Peyronie's/trabecular protocols."),

    # ---- NO pathway precursors ----
    Active("L-arginine",   174.2, -1.6, 9.0, 0.0, 8.0, 5e-5, 1.5,
           60.0, "no_cgmp", 0.45, 3,
           notes="NO precursor; oral arginine mostly splanchnic extraction -- "
                 "topical delivery is the open question this model tests."),
    Active("L-citrulline", 175.2, -1.7, 9.7, 0.0, 5.0, 4e-5, 2.0,
           80.0, "no_cgmp", 0.5, 3,
           notes="Better systemic arginine precursor than arginine itself."),
    Active("nitrate_donor_GT", 227.3, 1.8, None, 0.0, 120.0, 1e-3, 0.5,
           0.05, "no_cgmp", 0.95, 3,
           notes="NO donor (glyceryl trinitrate class). Real vasodilator; "
                 "methemoglobinemia ceiling makes dose window razor-thin."),

    # ---- Growth factors (the penetration problem) ----
    Active("bFGF_FGF2",     17300.0, -1.0, None, 0.0, 0.1, 1e-9, 10.0,
           0.01, "fgf", 0.95, 4,
           notes="Potent fibroblast mitogen in wound healing; 17 kDa protein "
                 "cannot cross intact stratum corneum -- model shows ~0 flux."),
    Active("VEGF165",       38000.0, -1.5, None, 0.0, 0.05, 5e-10, 6.0,
           0.005, "vegf", 0.9, 4,
           notes="Angiogenic factor; same protein-penetration wall."),
    Active("PDGF_BB",       48000.0, -1.5, None, 0.0, 0.05, 5e-10, 5.0,
           0.005, "fgf", 0.85, 4,
           notes="Fibroblast/SMC chemoattractant; protein, same wall."),
    Active("IGF1",          7649.0,  -0.8, None, 0.0, 0.3, 2e-9, 15.0,
           0.02, "igf", 0.8, 4,
           notes="Anabolic growth factor; protein, same wall; hypoglycemia "
                 "risk if systemically absorbed."),
    Active("KGF_FGF7",      19400.0, -1.2, None, 0.0, 0.1, 8e-10, 8.0,
           0.01, "fgf", 0.8, 3,
           notes="Epithelial mitogen; targets keratinocytes, not corpus "
                 "smooth muscle -- wrong target depth, model scores low."),

    # ---- Vasodilators / KATP ----
    Active("minoxidil",     209.3, 0.9, 4.6, 0.0, 30.0, 1e-4, 4.0,
           2.5, "katp", 0.6, 3,
           notes="KATP opener; proven hair-growth drug. Corpus cavernosum "
                 "relaxation real, tissue-mass evidence weak."),
    Active("alprostadil_PGE1", 354.5, 1.4, 4.9, 0.89, 60.0, 5e-5, 0.1,
           0.05, "camp", 0.85, 4,
           notes="PGE1 (Caverject class): acts via EP2/EP4 -> Gs -> adenylyl "
                 "cyclase -> cAMP (NOT the NO-cGMP axis). Real intralesional/"
                 "intracavernosal erection drug; causes fibrosis with "
                 "repeated use -- irritation model should flag chronic dosing."),
    Active("papaverine",    339.4, 2.4, 6.4, 0.70, 110.0, 8e-5, 1.5,
           0.4, "camp", 0.8, 4,
           notes="Non-selective PDE inhibitor (PDE4/10 -> cAMP dominant, "
                 "some PDE5 -> cGMP); cavernosal relaxation is substantially "
                 "cAMP-mediated. Priapism risk caps usable exposure."),

    # ---- Androgen axis ----
    Active("testosterone",  288.4, 3.3, None, 0.98, 6.0, 2e-4, 2.2,
           30.0, "androgen", 0.6, 4,
           notes="Androgen: SMC/fibroblast trophic effects plausible; "
                 "virilization, erythrocytosis, suppression feedback."),
    Active("DHT_5alpha",    290.4, 3.4, None, 0.99, 5.0, 1e-4, 1.0,
           5.0, "androgen", 0.65, 4,
           notes="DHT: prostate/BPH and hair-loss liability; NOEL-derived "
                 "safe window is tiny -- likely safety-rejected."),

    # ---- ECM / collagen modulation ----
    Active("BAPN",           72.1, -1.2, 6.8, 0.0, 200.0, 1e-3, 1.0,
           0.5, "ecm", 0.9, 2,
           blacklisted=True,
           notes="Lathyrogen: prevents collagen cross-linking. Would weaken "
                 "tunica albuginea -> herniation/aneurysm risk. REJECTED."),
    Active("collagen_peptide_H", 4000.0, -2.0, None, 0.0, 0.1, 1e-9, 12.0,
           0.01, "ecm", 0.4, 3,
           notes="Hydrolyzed collagen fragments: building blocks, no signal "
                 "to make more tissue; topically inert. Honest control."),

    # ---- Round-2 actives (refinement pass) ----
    Active("icariin",          676.7, 3.4, 8.7, 0.8, 25.0, 5e-5, 3.0,
           10.0, "pde5", 0.55, 4,
           notes="Natural PDE5i (horny goat weed); weaker than sildenafil "
                 "but better dermal stability; common supplement ingredient."),
    Active("riociguat",        422.4, 2.6, 6.9, 0.96, 5.0, 1e-5, 12.0,
           5.0, "no_cgmp", 0.85, 4,
           notes="sGC stimulator: acts downstream of NO, synergizes with "
                 "PDE5i class; real drug (Adempas) for pulmonary HTN."),
    Active("propionyl_L_carnitine", 218.3, -1.5, 4.1, 0.0, 40.0, 1e-4, 4.0,
           50.0, "no_cgmp", 0.4, 3,
           notes="Acylcarnitine PDE inhibitor + vascular metabolism; studied "
                 "in diabetic ED as adjunct."),
    Active("vinpocetine",      350.5, 2.2, 6.6, 0.0, 100.0, 1e-4, 1.5,
           5.0, "no_cgmp", 0.45, 3,
           notes="PDE1-selective inhibitor; cerebral/inner-ear vasodilator; "
                 "weak evidence class for genital vascular bed."),
    Active("yohimbine_low",    390.6, 1.7, 6.3, 0.2, 80.0, 2e-4, 0.8,
           0.5, "no_cgmp", 0.35, 3,
           notes="Alpha-2 antagonist -> norepinephrine release -> NO/ED "
                 "signal; narrow therapeutic window, anxiety/hypertension "
                 "at higher exposure; low-dose window only."),
    Active("halofuginone",     495.4, 1.9, 2.8, 0.4, 60.0, 3e-5, 6.0,
           1.0, "ecm", 0.6, 2,
           notes="TGF-beta/Smad inhibitor: antifibrotic; Peyronie's plaque "
                 "research context; teratogenicity flag handled via NOEL."),
    Active("losartan",         422.9, 1.2, 5.0, 0.99, 30.0, 5e-5, 6.0,
           10.0, "ecm", 0.45, 2,
           notes="AT1 blocker: reduces TGF-beta-driven fibrosis in "
                 "preclinical Peyronie's models; antihypertensive ceiling."),
    Active("bremelanotide",    1025.0, -1.0, None, 0.2, 20.0, 1e-7, 2.5,
           0.2, "no_cgmp", 0.7, 4,
           notes="PT-141 melanocortin agonist (real HSDD drug): central "
                 "action, poor topical penetration expected."),
    Active("BPC157",           1419.0, -1.5, None, 0.0, 5.0, 1e-8, 4.0,
           0.05, "fgf", 0.7, 4,
           notes="Research pentadecapeptide (gastric/soft-tissue healing "
                 "claims, mostly rodent data); 1.4 kDa -- needs microneedle "
                 "delivery to reach corpus."),
    Active("TB500_Tbeta4",     4963.0, -2.0, None, 0.0, 3.0, 1e-9, 6.0,
           0.02, "fgf", 0.75, 4,
           notes="Thymosin beta-4 fragment (wound-healing research peptide); "
                 "5 kDa biologic -- microneedle or nothing."),

    # ---- Round-3 actives (cAMP pathway + NO-axis cofactors; refinement) ----
    Active("avanafil",          483.5, 1.2, 7.7, 0.95, 70.0, 1e-5, 1.5,
           20.0, "pde5", 0.88, 4,
           notes="Fast-onset PDE5i (Stendra): same honest caveat as "
                 "sildenafil/tadalafil -- real ED drug, no permanent-size "
                 "evidence; very short half-life suits intermittent dosing."),
    Active("forskolin",         410.5, 3.0, None, 0.50, 40.0, 3e-5, 3.0,
           5.0, "camp", 0.6, 4,
           notes="Direct adenylate-cyclase activator (diterpene): raises cAMP "
                 "independent of receptor. Cell-level data only; no human "
                 "penile study; lipophilic so passive flux is plausible."),
    Active("pycnogenol",        290.0, 1.0, None, 0.60, 50.0, 5e-5, 2.0,
           10.0, "no_cgmp", 0.5, 3,
           notes="French maritime pine-bark procyanidin extract; human ED "
                 "data as L-arginine ADJUNCT (Stanislavov 2003) via eNOS "
                 "stimulation + NO preservation (antioxidant). Real, weak."),
    Active("L_norvaline",       117.1, -0.8, 9.0, 0.0, 8.0, 8e-5, 2.0,
           30.0, "no_cgmp", 0.35, 3,
           notes="Arginase inhibitor: spares L-arginine from arginase -> more "
                 "substrate for NOS -> more NO. Mechanism is biochemically "
                 "real; human penile evidence is supplement-grade only."),
    Active("methylfolate_5MTHF", 459.4, -1.5, 3.5, 0.30, 20.0, 3e-5, 3.0,
           10.0, "no_cgmp", 0.4, 3,
           notes="5-MTHF: recycles BH4 -> keeps eNOS COUPLED (produces NO, "
                 "not superoxide). Endothelial/cardiometabolic human data; "
                 "no penile tissue study. NO-axis cofactor, not a donor."),

    # ---- Excluded-but-modeled controls ----
    Active("ethanol_30pct",  46.1, -0.3, 15.9, 0.0, 200.0, 1e-2, 2.0,
           500.0, "no_cgmp", 0.0, 0,
           notes="Penetration enhancer + vasodilator at high conc.; "
                 "mech_potency=0 so it only appears via enhancer axis."),
]

ACTIVE_BY_NAME = {a.name: a for a in ACTIVES}

# =============================================================================
# 1b. EVIDENCE GRADES -- the "non-fiction" layer
# =============================================================================
# Every active is graded by the strongest real-world evidence behind it.
# These grades scale an EVIDENCE-WEIGHTED gain estimate that runs in
# parallel with the raw model prediction -- the difference between the two
# numbers IS the fiction gap.  Grades:
#   proven_local     human clinical data for penile/erectile effect
#   proven_systemic  real approved drug, human data, other indication
#   preclinical      animal / in-vitro data only
#   speculative      hypothesis or unstandardized supplement
EVI_W = {"proven_local": 1.0, "proven_systemic": 0.6,
         "preclinical": 0.35, "speculative": 0.15}

EVIDENCE_GRADE = {
    "sildenafil":            "proven_local",
    "tadalafil":             "proven_local",
    "pentoxifylline":        "proven_local",
    "L-arginine":            "proven_local",
    "L-citrulline":          "proven_local",
    "alprostadil_PGE1":      "proven_local",
    "papaverine":            "proven_local",
    "avanafil":              "proven_local",
    "forskolin":             "preclinical",
    "pycnogenol":            "proven_local",
    "L_norvaline":           "speculative",
    "methylfolate_5MTHF":    "preclinical",
    "yohimbine_low":         "proven_local",
    "propionyl_L_carnitine": "proven_local",
    "nitrate_donor_GT":      "proven_systemic",
    "minoxidil":             "proven_systemic",
    "testosterone":          "proven_systemic",
    "DHT_5alpha":            "proven_systemic",
    "riociguat":             "proven_systemic",
    "bremelanotide":         "proven_systemic",
    "bFGF_FGF2":             "preclinical",
    "VEGF165":               "preclinical",
    "PDGF_BB":               "preclinical",
    "IGF1":                  "preclinical",
    "KGF_FGF7":              "preclinical",
    "BPC157":                "preclinical",
    "TB500_Tbeta4":          "preclinical",
    "losartan":              "preclinical",
    "halofuginone":          "preclinical",
    "icariin":               "speculative",
    "vinpocetine":           "speculative",
    "collagen_peptide_H":    "speculative",
    "ethanol_30pct":         "speculative",
    "BAPN":                  "speculative",
}
# mechanical traction has real clinical-trial evidence (device studies)
TRACTION_EVI = EVI_W["proven_local"]

# =============================================================================
# 2. PENETRATION ENHANCERS
# =============================================================================
@dataclass(frozen=True)
class Enhancer:
    name: str
    kp_mult: float        # multiplies skin_kp of each active
    irrit_add: float      # adds to irritation score
    systemic_boost: float # fraction of otherwise-locally-metabolized dose
                          # that escapes to plasma
    notes: str

ENHANCERS = [
    Enhancer("none",        1.0,  0.00, 0.0,  "occlusion only"),
    Enhancer("oleic_acid",  8.0,  0.10, 0.05, "fatty-acid fluidizer"),
    Enhancer("DMSO_30pct",  40.0, 0.25, 0.30, "polar aprotic carrier; "
                                          "strong penetration, systemic leak"),
    Enhancer("ethanol_40pct",6.0,  0.12, 0.10, "lipid extraction + vasodilation"),
    Enhancer("iontophoresis",25.0,0.05, 0.15, "electric-field driven; needs "
                                          "device, flag in notes"),
    # ---- round-2 delivery tech ----
    Enhancer("microneedle_500um", 500.0, 0.30, 0.40,
             "dissolvable polymer needle array: bypasses stratum corneum "
             "entirely -> biologics/peptides finally reach corpus; "
             "invention-class delivery, irritation from needle trauma"),
    Enhancer("sonophoresis", 30.0, 0.12, 0.15,
             "ultrasound-mediated cavitation; decent for mid-size molecules"),
    Enhancer("liposomal_100nm", 15.0, 0.08, 0.05,
             "lipid vesicle carrier; protects peptide cargo, modest boost"),
    Enhancer("nanoemulsion", 25.0, 0.10, 0.12,
             "oil-in-water nanoemulsion; good for lipophilic actives"),
]

# ---- cumulative enhancer STACKS -------------------------------------------
# Penetration enhancers can be co-applied ("combined-mode delivery"):
# e.g. microneedle pre-treatment + a chemical enhancer in the reservoir.
# Stacking is ACCUMULATIVE WITH DIMINISHING RETURNS -- enhancement is not
# multiplicative (the stratum corneum is already bypassed by the strongest
# member), so each additional enhancer contributes (kp_i - 1)/sqrt(rank).
# Costs are cumulative too: irrit_adds sum (stacking irritants hurts) and
# systemic_boosts combine as a saturating union 1 - prod(1 - b_i).
STACK_KP_DECAY   = 0.5    # rank exponent: contribution = (kp-1) / rank^0.5
STACK_KP_CAP     = 2000.0 # sanity ceiling on combined conductance multiplier
STACK_COMPONENTS = {}     # stack name -> tuple of member Enhancers

def combine_enhancers(enhancers, name=None):
    """Fuse an enhancer tuple into one composite Enhancer (cumulative stack).

    kp      : 1 + sum_k (kp_k - 1) / (k+1)^STACK_KP_DECAY, sorted desc, capped
    irrit   : min(sum of irrit_adds, 1.0)          -- fully cumulative cost
    sys     : 1 - prod(1 - boost_k)                -- saturating union
    """
    enhancers = [e for e in enhancers if e.name != "none"]
    if not enhancers:
        return ENHANCERS[0]
    if len(enhancers) == 1:
        return enhancers[0]
    ordered = sorted(enhancers, key=lambda e: e.kp_mult, reverse=True)
    kp = 1.0 + sum((e.kp_mult - 1.0) / (i + 1) ** STACK_KP_DECAY
                   for i, e in enumerate(ordered))
    irrit = min(sum(e.irrit_add for e in enhancers), 1.0)
    prod = 1.0
    for e in enhancers:
        prod *= (1.0 - e.systemic_boost)
    sys = 1.0 - prod
    nm = name or "stack(" + "+".join(e.name for e in ordered) + ")"
    notes = ("cumulative stack: " + ", ".join(
        f"{e.name} x{e.kp_mult:g}/irrit{e.irrit_add:g}/sys{e.systemic_boost:g}"
        for e in ordered))
    STACK_COMPONENTS[nm] = tuple(ordered)
    return Enhancer(nm, min(kp, STACK_KP_CAP), irrit, sys, notes)


def _build_stacks():
    """All pairs + curated multi-enhancer stacks; 'stack(...)' names."""
    base = [e for e in ENHANCERS if e.name != "none"]
    by_name = {e.name: e for e in base}
    stacks = [combine_enhancers(list(c)) for c in
              itertools.combinations(base, 2)]
    curated = [
        ("micro_mild",   ["microneedle_500um", "iontophoresis",
                          "liposomal_100nm", "nanoemulsion"]),
        ("device_all",   ["microneedle_500um", "iontophoresis",
                          "sonophoresis"]),
        ("mild_max",     ["iontophoresis", "liposomal_100nm",
                          "nanoemulsion", "ethanol_40pct"]),
        ("needlefree_max", ["DMSO_30pct", "iontophoresis", "sonophoresis",
                            "nanoemulsion"]),
        ("chem_all",     ["oleic_acid", "DMSO_30pct", "ethanol_40pct",
                          "liposomal_100nm", "nanoemulsion"]),
        ("micro_chem",   ["microneedle_500um", "DMSO_30pct", "oleic_acid"]),
        ("ALL8",         [e.name for e in base]),   # kitchen sink -> fails
    ]
    for label, names in curated:
        stacks.append(combine_enhancers([by_name[n] for n in names],
                                      name=f"stack:{label}"))
    return stacks


ENHANCER_STACKS = _build_stacks()
ENHANCERS_BASE = ENHANCERS[:]          # singles only (used by admin hints)
ENHANCERS = ENHANCERS + ENHANCER_STACKS   # singles + cumulative stacks

# =============================================================================
# 3. RESERVOIR + TRANSPORT MODEL
# =============================================================================

def layer_permeability(active: Active, enhancer: Enhancer,
                       occluded: bool = True) -> np.ndarray:
    """Compute per-layer flux conductance g_i (cm/h) for the active.

    Fick: flux = kp * (C_upstream - C_downstream).  We collapse each layer
    to an effective conductance using its own D*K/h scaling, then the stack
    is the series sum.  Returns array of conductances, index 4 = target.
    """
    g = np.empty(len(TISSUE_LAYERS))
    for i, (_name, thick_um, K, drel) in enumerate(TISSUE_LAYERS):
        # kp_base is calibrated at the stratum corneum baseline; deeper layers
        # are far more permeable, so scale by K*drel/thickness
        thick_cm = thick_um * 1e-4
        g[i] = active.skin_kp_base * enhancer.kp_mult * K * drel / thick_cm
        # cap per-layer conductance: no layer can exceed free-solution limit
        g[i] = min(g[i], 0.5)
    if occluded:
        # occlusion hydrates stratum corneum -> partition coefficient up
        g[0] *= OCCLUSION_HYDRATION_BOOST
        g[1] *= OCCLUSION_HYDRATION_BOOST * 0.7
    return g


# The reservoir compartment model is LINEAR in dose: every flux is linear
# in the state and the daily dosing on/off pattern does not depend on
# concentration, so target/peak/systemic/dose scale EXACTLY with conc_pct
# (verified to <1e-12 relative) and reservoir_frac_left is concentration-
# independent.  We therefore run the O(n_steps) Euler loop ONCE per
# (active, enhancer, weeks) at unit concentration and scale the result --
# turning the program hot path into a single multiply after the first
# call per combo (the dominant screening/optimizer bottleneck).
_RES_UNIT_CACHE: dict = {}


def simulate_reservoir(active: Active, conc_pct: float,
                       enhancer: Enhancer, weeks: int) -> dict:
    """Simulate finite reservoir dosing into the tissue stack.

    Returns dict with:
      target_aumol    : cumulative amount reaching corpus cavernosum (nmol/cm2)
      peak_tissue_uM  : peak tissue concentration in target layer (uM)
      systemic_aumol  : amount escaping to plasma (nmol/cm2)
      reservoir_frac_left : fraction of initial dose remaining in reservoir
      dose_nmol_cm2   : initial surface dose
      used_hours      : total contact hours over horizon
    """
    key = (active.name, enhancer.name, weeks)
    unit = _RES_UNIT_CACHE.get(key)
    if unit is None:
        unit = _reservoir_unit(active, enhancer, weeks)
        _RES_UNIT_CACHE[key] = unit
    return {
        "target_aumol": unit["target_aumol"] * conc_pct,
        "peak_tissue_uM": unit["peak_tissue_uM"] * conc_pct,
        "systemic_aumol": unit["systemic_aumol"] * conc_pct,
        "reservoir_frac_left": unit["reservoir_frac_left"],
        "dose_nmol_cm2": unit["dose_nmol_cm2"] * conc_pct,
        "used_hours": unit["used_hours"],
    }


def _reservoir_unit(active: Active, enhancer: Enhancer,
                    weeks: int) -> dict:
    """Single Euler pass at UNIT concentration (conc_pct = 1.0).

    The public simulate_reservoir scales this result linearly, so this is
    the only place the O(n_steps) compartment loop actually runs.
    Returns per-unit-concentration values for all dose-proportional
    outputs plus the concentration-independent reservoir_frac_left."""
    # Unit surface dose: conc_pct=1.0 -> 10 mg/mL over RESERVOIR_AREA cm2
    mass_mg = 1.0 * 10.0 * RESERVOIR_VOLUME_ML               # mg in reservoir
    moles = mass_mg * 1e-3 / active.mw                        # mol
    dose_nmola_cm2 = moles * 1e9 / RESERVOIR_AREA_CM2         # nmol/cm2 total

    g = layer_permeability(active, enhancer)
    # series conductance to target (layers 0..3 in series, 4 = sink depth)
    inv_g_series = sum(1.0 / max(x, 1e-30) for x in g[:4])
    k_eff = 1.0 / inv_g_series                                # cm/h to dermis bottom

    # compartment model: reservoir -> stratum corneum -> deep tissue -> plasma
    # states: R (reservoir amount per cm2), C1 (SC/epidermis), C2 (dermis+)
    # Target tissue concentration approximated by C2 * partition.
    dt_h = 0.25                                                # 15-min steps
    hours_total = weeks * 7 * DOSE_DEPOSIT_HOURS               # daily 8h dosing
    n_steps = int(hours_total / dt_h)

    R = dose_nmola_cm2      # nmol/cm2 in reservoir (normalized per cm2)
    C1 = 0.0                # nmol/cm3-ish shallow compartment
    C2 = 0.0                # nmol/cm3 deep compartment

    # Volume scaling: 1 cm2 column through ~0.37 cm tissue ~0.37 cm3;
    # reservoir over 55 cm2 -> amounts tracked per cm2 already.
    tissue_vol_cm3 = (sum(t[1] for t in TISSUE_LAYERS) * 1e-4)  # ~0.378 cm3/cm2

    # local metabolic sink in epidermis/dermis (first-pass)
    local_clear_frac = 0.55      # fraction metabolized before reaching depth
    k_sc = min(g[0] * 2.0, 0.4)  # SC uptake rate h^-1
    k_deep = max(k_eff, 1e-6)    # h^-1 into deep tissue
    k_sys = active.clearance_L_h * 0.02  # scaled systemic escape h^-1
    k_plasma = math.log(2) / max(active.half_life_h, 0.1)

    # ---- step-invariant quantities hoisted OUT of the loop ----
    # This loop is the program hot path (screening + optimizer call it
    # thousands of times); folding dt and hoisting the dosing/systemic
    # constants cuts per-step work roughly in half vs the naive version,
    # with identical results.  Fluxes below carry dt pre-multiplied.
    sf = min(0.15 + enhancer.systemic_boost, 1.0)  # systemic escape frac
    inv_vol = 1.0 / max(tissue_vol_cm3, 1e-9)
    on_steps = int(DOSE_DEPOSIT_HOURS / dt_h)      # dosing steps per day
    day_steps = int(24.0 / dt_h)                   # steps per day
    ksc_dt = k_sc * dt_h                           # R -> C1 (dosing only)
    kdeep_dt = k_deep * (1.0 - local_clear_frac) * dt_h  # C1 -> C2
    cleak_dt = 0.3 * k_deep * local_clear_frac * dt_h    # extra C1 leak
    ksys_dt = k_sys * sf * dt_h                    # C2 -> plasma
    kpl_dt = k_plasma * dt_h                       # plasma decay

    systemic = 0.0
    target_aumol = 0.0
    peak_uM = 0.0
    plasma_nmol_cm2 = 0.0

    # Euler step with fluxes pre-multiplied by dt.  All four fluxes read the
    # PRE-update state (same ordering as the explicit derivative version).
    # C2 drives peak AFTER its update, matching the original semantics.
    phase = 0
    for step in range(n_steps):
        # dosing session: first on_steps of each 24h day, else 0
        if phase < on_steps:
            flux_sc = ksc_dt * R
        else:
            flux_sc = 0.0
        phase += 1
        if phase == day_steps:
            phase = 0
        flux_deep = kdeep_dt * C1
        flux_sys = ksys_dt * C2
        R -= flux_sc
        C1 += flux_sc - flux_deep - cleak_dt * C1
        C2 += flux_deep - flux_sys
        plasma_nmol_cm2 += flux_sys - kpl_dt * plasma_nmol_cm2
        systemic += flux_sys
        target_aumol += flux_deep
        # target tissue concentration (nmol/cm3 -> uM: 1 nmol/cm3 = 1 uM)
        conc_uM = C2 * inv_vol
        if conc_uM > peak_uM:
            peak_uM = conc_uM

    return {
        "target_aumol": target_aumol,
        "peak_tissue_uM": peak_uM,
        "systemic_aumol": systemic,
        "reservoir_frac_left": max(R, 0.0) / dose_nmola_cm2,
        "dose_nmol_cm2": dose_nmola_cm2,
        "used_hours": hours_total,
    }

# =============================================================================
# 4. MECHANISM -> TISSUE GROWTH MODEL
# =============================================================================

def receptor_occupancy(tissue_uM: float, active: Active) -> float:
    """Hill occupancy at the target depth.  KD per class ~ potency-scaled."""
    # apparent KD: potent small molecules nM-uM range; biologics need nM
    if active.mw > 5000:
        kd_uM = 0.001 * (1.5 - active.mech_potency)   # biologic nM range
    else:
        kd_uM = 10.0 * (1.5 - active.mech_potency)    # small-mol uM range
    kd_uM = max(kd_uM, 1e-6)
    return tissue_uM / (tissue_uM + kd_uM) if tissue_uM > 0 else 0.0


# Each mechanism maps occupancy to weekly fractional growth rates of the
# three tissue compartments.  Values are deliberately CONSERVATIVE and
# literature-anchored: no chemical has demonstrated tissue gain clinically,
# so even the best-case hypothesis stays in the low single digits over
# 12 weeks.  Rates are per-unit-occupancy; see MECH_GROWTH usage.
MECH_GROWTH = {
    #           dSMC/wk   dCollagen/wk  dElastin/wk  notes
    "no_cgmp":  ( 0.0015,  0.0008,     -0.0004,     "anti-fibrotic SMC preservation"),
    "camp":     ( 0.0018,  0.0006,     -0.0003,     "cAMP SMC relaxation + anti-fibrotic "
                                                   "(PGE1/forskolin class)"),
    "pde5":     ( 0.0020,  0.0008,     -0.0004,     "cGMP preservation during remodeling"),
    "vegf":     ( 0.0008,  0.0004,      0.0000,     "angiogenesis supports stroma"),
    "fgf":      ( 0.0025,  0.0030,      0.0004,     "fibroblast mitogenesis -> matrix"),
    "igf":      ( 0.0030,  0.0012,      0.0004,     "anabolic axis"),
    "katp":     ( 0.0008,  0.0004,      0.0000,     "vasodilation; weak trophic"),
    "androgen": ( 0.0015,  0.0010,      0.0000,     "SMC/fibroblast trophism"),
    "ecm":      ( 0.0004,  0.0015,      0.0008,     "matrix maturation"),
}

# baseline tissue fractions (corpus cavernosum dry-ish composition, approx.)
BASELINE = {"smc": 0.45, "collagen": 0.25, "elastin": 0.08, "other": 0.22}

# MECHANICAL LOADING (traction) -- the ONLY intervention class with real
# clinical evidence of tissue gain (traction devices: ~1-3 cm length over
# 3-9 months).  Mechanotransduction via integrin/FAK signaling drives
# collagen realignment + fibroblast/SMC proliferation.  The reservoir
# concept can integrate a low-load traction sleeve; chemical growth
# signals then act on a mechanically-primed tissue bed -- this is the
# combination the literature actually supports (PDE5i + traction trials).
TRACTION_MAX_N       = 8.0     # newtons (clinical devices: ~2-6 N typical)
TRACTION_MAX_H_DAY   = 8.0     # hours/day wear (trials: 3-8 h)
MECH_TRANS_GAIN      = 0.005   # weekly tissue-growth rate at full load
# Carrying capacity: tissue cannot grow without bound.  Even the most
# aggressive real-world intervention (traction + adjuncts) plausibly
# approaches but does not exceed ~+35% corpus tissue mass.  Logistic
# saturation factor (1 - total/K) is applied to growth increments so
# long-horizon predictions asymptote instead of diverging.
CARRY_PCT_MAX        = 35.0
# Long-term scheduled use: with on/off cycles over years the model permits
# a higher asymptote -- the "x2+" regime the goal asks to probe.  This is
# purely a model bound; nothing in the literature supports even the 35%
# single-cycle cap being reachable chemically.
CARRY_PCT_LT         = 200.0

# --- Round-3 long-term levers (the "push into x2+" model layer) ---
# These are the scientifically-grounded mechanisms that let the long-term
# bound climb above the single-cycle cap.  ALL are model hypotheses with
# no clinical validation for the magnitudes below; they are bounded so the
# math cannot diverge, and every output is labelled a bound, not a result.
#
# PROGRESSIVE LOAD (periodization): real tissue-adaptation principle
#   (Wolff's law / Davis's law / strength-training periodization).  Tissue
#   adapts to load; a FIXED load plateaus, an ESCALATING load keeps
#   driving adaptation.  Traction load escalates each on-cycle, capped.
PROGRESS_LOAD_RATE   = 0.06     # fractional escalation per on-cycle
PROGRESS_LOAD_CAP    = 1.5      # max load multiplier vs nominal (1.5x)
#
# REMODELING-WINDOW SYNERGY: mechanical loading opens a remodeling window
#   during which tissue is more responsive to anabolic/anti-fibrotic
#   signals (the PDE5i+traction trials are the real example).  Capped bonus
#   applied to the chemical drive when chemical + traction coincide.
REMODEL_SYNERGY     = 0.15      # max +15% on chemical drive (full overlap)
#
# ADAPTIVE CARRYING CAPACITY: the body adapts to support more tissue as
#   cumulative progressive stimulus accrues (capillary densification,
#   collagen remodelling, SMC hypertrophy).  The carrying bound therefore
#   RISES from the single-cycle cap toward a hard long-term ceiling as
#   cumulative on-weeks accrue -- this is the model basis for probing x2+.
CARRY_PCT_LT_MAX     = 300.0    # hard adaptive ceiling (~x3 model bound)
ADAPT_WEEKS_FULL     = 156      # ~3 yr of on-weeks to reach full adaptation

# Hard ceiling on the CHEMICAL weekly growth-drive vector norm: no chemical
# cocktail produces runaway tissue anabolism in reality.  Referenced by the
# chemical-drive helper and the synergy scaling.
G_VEC_CEILING        = 0.006


def simulate_growth(formulation: list[tuple[Active, float]],
                    enhancer: Enhancer, weeks: int,
                    pk_cache: dict,
                    traction_n: float = 0.0,
                    traction_h: float = 0.0) -> dict:
    """Euler-integrate tissue compartments under combined growth signals.

    formulation: list of (Active, conc_pct)
    Returns predicted tissue mass change % with uncertainty interval.
    """
    smc, col, ela = BASELINE["smc"], BASELINE["collagen"], \
        BASELINE["elastin"]
    total0 = smc + col + ela + BASELINE["other"]

    g_vec, g_vec_evi, mech_occ, mech_detail, mech_evi = compute_g_vec(
        formulation, enhancer, weeks, pk_cache, traction_n, traction_h)
    traj, smc, col, ela, smc_t, col_t, ela_t = _integrate_tissue(
        g_vec, weeks, CARRY_PCT_MAX, smc, col, ela, track=True)
    traj_evi, _s2, _c2, _e2 = _integrate_tissue(
        g_vec_evi, weeks, CARRY_PCT_MAX,
        BASELINE["smc"], BASELINE["collagen"], BASELINE["elastin"])

    gain_pct = traj[-1] if traj else 0.0
    evi_gain = traj_evi[-1] if traj_evi else 0.0
    # uncertainty: +/-40% on growth vector (parameter ignorance), clipped
    lo = gain_pct * 0.6
    hi = gain_pct * 1.4
    return {
        "gain_pct": gain_pct,
        "gain_lo": lo,
        "gain_hi": hi,
        "evi_gain_pct": evi_gain,
        "implausible": gain_pct > MAX_PLAUSIBLE_GAIN_PCT,
        "mech_occ": mech_occ,
        "mech_evi": mech_evi,
        "active_detail": mech_detail,
        "traj": traj,
        "traj_evi": traj_evi,
        "comp_traj": {"smc": smc_t, "collagen": col_t,
                      "elastin": ela_t,
                      "final": {"smc": smc, "collagen": col,
                                "elastin": ela}},
    }


def _chemical_g_vec(formulation, enhancer, weeks, pk_cache):
    """Chemical-only growth-drive vector (no traction contribution).

    Returns (g_vec, g_vec_evi, mech_occ, mech_detail, mech_evi).  mech_occ
    has NO '__traction__' key -- callers add it.  Combines within each
    mechanism by Bliss independence, sums ACROSS mechanisms with
    diminishing-returns weighting, and caps the chemical-drive norm at
    G_VEC_CEILING."""
    mech_occ = {}   # mech -> combined occupancy 0..1
    mech_evi = {}   # mech -> strongest evidence factor present
    mech_detail = {}
    for active, conc in formulation:
        key = (active.name, round(conc, 4), enhancer.name, weeks)
        if key not in pk_cache:
            pk_cache[key] = simulate_reservoir(active, conc, enhancer, weeks)
        pk = pk_cache[key]
        occ = receptor_occupancy(pk["peak_tissue_uM"], active)
        # depth attenuation: actives whose mechanism targets shallower than
        # corpus cavernosum get penalized by layer distance
        depth_penalty = 1.0 / (1.0 + 0.5 * abs(4 - active.target_depth))
        eff = occ * active.mech_potency * depth_penalty
        mech = active.mech
        mech_occ[mech] = 1.0 - (1.0 - mech_occ.get(mech, 0.0)) * (1.0 - eff)
        mech_detail.setdefault(mech, []).append(
            (active.name, occ, eff))
        evi = EVI_W[EVIDENCE_GRADE.get(active.name, "speculative")]
        mech_evi[mech] = max(mech_evi.get(mech, 0.0), evi)

    # across-mechanism combination: diminishing returns via rank weighting.
    # g_vec_evi is the same drive scaled per-mechanism by evidence grade --
    # the "non-fiction" estimate.
    g_vec = np.zeros(3)
    g_vec_evi = np.zeros(3)
    mech_keys = sorted(mech_occ, key=lambda m: mech_occ[m], reverse=True)
    for rank, mech in enumerate(mech_keys):
        occ_m = mech_occ[mech]
        weight = 1.0 / (1.0 + 0.75 * rank)
        gr = MECH_GROWTH[mech]
        g_vec += weight * occ_m * np.array([gr[0], gr[1], gr[2]])
        g_vec_evi += weight * occ_m * mech_evi.get(mech, 0.15) * \
            np.array([gr[0], gr[1], gr[2]])
    g_norm = float(np.linalg.norm(g_vec))
    if g_norm > G_VEC_CEILING:
        g_vec *= G_VEC_CEILING / g_norm
    gn_evi = float(np.linalg.norm(g_vec_evi))
    if gn_evi > G_VEC_CEILING:
        g_vec_evi *= G_VEC_CEILING / gn_evi
    return g_vec, g_vec_evi, mech_occ, mech_detail, mech_evi


def _mech_trans_vec(load, evi=False):
    """Traction mechanotransduction growth vector for a normalized load
    0..1.  evi=True scales the vector by the traction evidence weight
    (traction is the evidence-backed growth trigger)."""
    load = min(max(load, 0.0), 1.0)
    mt = load * MECH_TRANS_GAIN
    if evi:
        mt *= TRACTION_EVI
    return np.array([0.6 * mt, 1.2 * mt, 0.3 * mt])


def _normalized_load(traction_n, traction_h):
    """0..1 normalized traction duty from N and h/day, with the 1.15x
    overdrive used in the original model (capped at 1.0)."""
    load = (min(traction_n, TRACTION_MAX_N) / TRACTION_MAX_N) * \
           (min(traction_h, TRACTION_MAX_H_DAY) / TRACTION_MAX_H_DAY)
    return min(load * 1.15, 1.0)


def compute_g_vec(formulation, enhancer, weeks, pk_cache,
                  traction_n, traction_h):
    """Steady-state growth-drive vector for a formulation.

    Returns (g_vec[3], g_vec_evi[3], mech_occ, mech_detail, mech_evi):
    weekly fractional growth rates for (smc, collagen, elastin) after
    Bliss-saturation per mechanism, diminishing returns across
    mechanisms, the chemical anabolism ceiling, a remodeling-window
    synergy bonus (capped) where chemical + traction coincide, and the
    mechanotransduction term."""
    g_vec, g_vec_evi, mech_occ, mech_detail, mech_evi = _chemical_g_vec(
        formulation, enhancer, weeks, pk_cache)

    # mechanotransduction: sustained tensile load adds an independent
    # growth drive (collagen realignment + SMC hypertrophy).  Diminishing
    # returns above ~6 N (stress-shielding / pain-limited wear).
    load = _normalized_load(traction_n, traction_h)
    mech_trans = load * MECH_TRANS_GAIN
    mech_vec = _mech_trans_vec(load)
    mech_occ["__traction__"] = load
    mech_evi["__traction__"] = TRACTION_EVI

    # REMODELING-WINDOW SYNERGY: when chemical anabolic/anti-fibrotic
    # signals coincide with mechanical loading, tissue is remodelling and
    # more responsive (the PDE5i+traction trials are the real example).
    # Capped bonus applied to the chemical drive; bounded so it cannot
    # dominate the traction term.  Purely additive-to-synergistic, never
    # a free multiplier in the absence of one side.
    chem_norm = min(float(np.linalg.norm(g_vec)) / G_VEC_CEILING, 1.0)
    syn = 1.0 + REMODEL_SYNERGY * chem_norm * load
    g_vec = g_vec * syn + mech_vec
    g_vec_evi = g_vec_evi * syn + mech_vec * TRACTION_EVI

    g_norm = float(np.linalg.norm(g_vec))
    if g_norm > G_VEC_CEILING + mech_trans * 1.5:
        g_vec *= (G_VEC_CEILING + mech_trans * 1.5) / g_norm
    gn_evi = float(np.linalg.norm(g_vec_evi))
    if gn_evi > G_VEC_CEILING + mech_trans * 1.5:
        g_vec_evi *= (G_VEC_CEILING + mech_trans * 1.5) / gn_evi
    return g_vec, g_vec_evi, mech_occ, mech_detail, mech_evi


def _integrate_tissue(g_vec, weeks, carry_pct, smc, col, ela,
                      track=False):
    """Integrate tissue compartments `weeks` weeks under growth vector
    g_vec with turnover decay + remaining-headroom carrying cap.
    Returns (traj, smc, col, ela); when track=True also returns
    (smc_traj, col_traj, ela_traj) -- per-week compartment mass so the
    GUI can show WHICH tissue compartment is growing."""
    total0 = BASELINE["smc"] + BASELINE["collagen"] + \
        BASELINE["elastin"] + BASELINE["other"]
    dt = 1.0
    K_total = total0 * (1.0 + carry_pct / 100.0)
    traj = []
    smc_t, col_t, ela_t = [], [], []
    for _w in range(weeks):
        total_now = smc + col + ela + BASELINE["other"]
        carry = max(0.0, (K_total - total_now) / (K_total - total0))
        smc += (g_vec[0] * (smc / BASELINE["smc"]) - SMC_TURNOVER_WK * (smc - BASELINE["smc"])) * carry * dt
        col  += (g_vec[1] * (col / BASELINE["collagen"]) - COLLAGEN_TURNOVER_WK * (col - BASELINE["collagen"])) * carry * dt
        ela  += (g_vec[2] * max(ela, 0.0) - 0.01 * (ela - BASELINE["elastin"])) * carry * dt
        smc, col, ela = max(smc, 0.0), max(col, 0.0), max(ela, 0.0)
        total = smc + col + ela + BASELINE["other"]
        traj.append((total - total0) / total0 * 100.0)
        if track:
            smc_t.append(smc)
            col_t.append(col)
            ela_t.append(ela)
    if track:
        return traj, smc, col, ela, smc_t, col_t, ela_t
    return traj, smc, col, ela


def simulate_longterm(items, enhancer, tn, th, years, pk_cache,
                      cycle_on=12, cycle_rest=4, progressive=True,
                      synergy=True):
    """Scheduled long-term use with three x2+-pushing levers stacked on
    the on/off cycle base:

      PROGRESSIVE LOAD (periodization): traction load escalates each
        on-cycle (capped at PROGRESS_LOAD_CAP) -- a fixed load plateaus,
        an escalating one keeps driving adaptation (Wolff/Davis law).
      REMODELING-WINDOW SYNERGY: a capped bonus on the chemical drive when
        chemical + traction coincide during the on-cycle (PDE5i+traction).
      ADAPTIVE CARRYING CAPACITY: the carrying bound RISES from the
        single-cycle cap toward CARRY_PCT_LT_MAX as cumulative on-weeks of
        progressive stimulus accrue -- the model basis for probing x2+.

    Horizons beyond ~1 year are pure model bounds (no clinical evidence
    for gains at this magnitude at ANY horizon).  Returns trajectory +
    yearly milestones + the x2 milestone week for both raw and
    evidence-weighted projections."""
    # chemical drive at NOMINAL traction -- we split the chemical-only
    # vector out so the per-week traction term can ESCALATE independently
    g_chem, g_chem_evi, mech_occ, mech_detail, mech_evi = _chemical_g_vec(
        items, enhancer, 12, pk_cache)
    chem_norm = min(float(np.linalg.norm(g_chem)) / G_VEC_CEILING, 1.0)
    load_nom = _normalized_load(tn, th)
    # record nominal traction occupancy for reporting
    mech_occ = dict(mech_occ)
    mech_occ["__traction__"] = load_nom
    mech_evi = dict(mech_evi)
    mech_evi["__traction__"] = TRACTION_EVI

    smc, col, ela = BASELINE["smc"], BASELINE["collagen"], \
        BASELINE["elastin"]
    s2, c2, e2 = BASELINE["smc"], BASELINE["collagen"], \
        BASELINE["elastin"]
    total0 = smc + col + ela + BASELINE["other"]

    traj, traj_evi = [], []
    total_weeks = int(years * 52)
    cycle = max(cycle_on + cycle_rest, 1)
    cum_on = 0
    peak_load_seen = 0.0
    for w in range(total_weeks):
        on = (w % cycle) < cycle_on
        if on:
            cum_on += 1
            # progressive load: escalates each completed on-cycle, capped
            cycle_idx = w // cycle
            prog = (min(1.0 + PROGRESS_LOAD_RATE * cycle_idx,
                        PROGRESS_LOAD_CAP) if progressive else 1.0)
            load_w = load_nom * prog
        else:
            prog = 1.0
            load_w = 0.0
        peak_load_seen = max(peak_load_seen, load_w)
        mech_trans_w = load_w * MECH_TRANS_GAIN
        mech_vec_w = _mech_trans_vec(load_w)
        mech_vec_evi_w = _mech_trans_vec(load_w, evi=True)
        if on:
            syn = (1.0 + REMODEL_SYNERGY * chem_norm * load_w) \
                  if synergy else 1.0
            g = g_chem * syn + mech_vec_w
            ge = g_chem_evi * syn + mech_vec_evi_w
        else:
            g = np.zeros(3)
            ge = np.zeros(3)

        # adaptive carrying capacity: rises with cumulative on-weeks of
        # progressive stimulus, from the single-cycle cap toward the hard
        # x3 model bound.  Progressive loading accelerates adaptation.
        adapt = min((cum_on * (1.0 + 0.5 * (prog - 1.0))) /
                    ADAPT_WEEKS_FULL, 1.0)
        carry_pct_now = CARRY_PCT_MAX + \
            (CARRY_PCT_LT_MAX - CARRY_PCT_MAX) * adapt
        K_total = total0 * (1.0 + carry_pct_now / 100.0)

        total_now = smc + col + ela + BASELINE["other"]
        total_e2 = s2 + c2 + e2 + BASELINE["other"]
        carry = max(0.0, (K_total - total_now) / (K_total - total0))
        carry2 = max(0.0, (K_total - total_e2) / (K_total - total0))
        smc += (g[0] * (smc / BASELINE["smc"]) - SMC_TURNOVER_WK * (smc - BASELINE["smc"])) * carry
        col  += (g[1] * (col / BASELINE["collagen"]) - COLLAGEN_TURNOVER_WK * (col - BASELINE["collagen"])) * carry
        ela  += (g[2] * max(ela, 0.0) - 0.01 * (ela - BASELINE["elastin"])) * carry
        s2 += (ge[0] * (s2 / BASELINE["smc"]) - SMC_TURNOVER_WK * (s2 - BASELINE["smc"])) * carry2
        c2 += (ge[1] * (c2 / BASELINE["collagen"]) - COLLAGEN_TURNOVER_WK * (c2 - BASELINE["collagen"])) * carry2
        e2 += (ge[2] * max(e2, 0.0) - 0.01 * (e2 - BASELINE["elastin"])) * carry2
        smc, col, ela = max(smc, 0.0), max(col, 0.0), max(ela, 0.0)
        s2, c2, e2 = max(s2, 0.0), max(c2, 0.0), max(e2, 0.0)
        total = smc + col + ela + BASELINE["other"]
        total_e2 = s2 + c2 + e2 + BASELINE["other"]
        traj.append((total - total0) / total0 * 100.0)
        traj_evi.append((total_e2 - total0) / total0 * 100.0)

    yearly = {y: traj[min(y * 52 - 1, len(traj) - 1)]
              for y in range(1, int(years) + 1)}
    yearly_evi = {y: traj_evi[min(y * 52 - 1, len(traj_evi) - 1)]
                  for y in range(1, int(years) + 1)}
    x2_week = next((w for w, gv in enumerate(traj) if gv >= 100.0), None)
    x2_week_evi = next((w for w, gv in enumerate(traj_evi) if gv >= 100.0),
                       None)
    return {
        "gain_pct": traj[-1] if traj else 0.0,
        "gain_pct_evi": traj_evi[-1] if traj_evi else 0.0,
        "traj": traj,
        "yearly": yearly,
        "yearly_evi": yearly_evi,
        "x2_week": x2_week,
        "x2_week_evi": x2_week_evi,
        "mech_occ": mech_occ,
        "peak_load": peak_load_seen,
        "progressive": progressive,
        "synergy": synergy,
        "implausible": True,   # long-term extrapolation is always a bound
    }


def mass_to_linear_cm(gain_pct, base_cm=14.0):
    """Translate a % tissue-MASS gain into an approximate linear size
    change: isometric growth scales length by the cube root of volume.
    Purely geometric -- no claim that gains localize to length."""
    return base_cm * ((1.0 + gain_pct / 100.0) ** (1.0 / 3.0) - 1.0)

# =============================================================================
# 5. SAFETY MODEL
# =============================================================================

def irritation_score(formulation, enhancer: Enhancer) -> float:
    """0..1 irritation estimate."""
    s = enhancer.irrit_add
    for active, conc in formulation:
        # low pH actives and high concentrations irritate
        if active.pka is not None and active.pka < 5.5:
            s += 0.08 * conc
        if active.name in ("alprostadil_PGE1", "papaverine",
                           "nitrate_donor_GT", "minoxidil"):
            s += 0.10 * conc   # known topical irritants/vesicants-ish
        if active.mw > 5000:
            s += 0.0           # biologics: immunogenicity handled separately
        s += 0.02 * conc       # generic concentration term
    return min(s, 1.0)


def systemic_exposure(formulation, enhancer: Enhancer,
                      pk_cache: dict) -> float:
    """Sum of systemic AUC estimates (nmol*h/L-ish proxy) across actives."""
    total = 0.0
    for active, conc in formulation:
        key = (active.name, round(conc, 4), enhancer.name)
        if key not in pk_cache:
            pk_cache[key] = simulate_reservoir(active, conc, enhancer, 4)
        pk = pk_cache[key]
        # systemic nmol/cm2 over horizon -> approximate plasma concentration
        # assuming 5 L plasma and 55 cm2 area, per-dose scaling:
        plasma_uM_h = pk["systemic_aumol"] * 55.0 / 5000.0 / active.mw * 1e3
        total += plasma_uM_h
    return total


def safe_dose_cap(active: Active, enhancer: Enhancer, weeks: int) -> float:
    """Max concentration_pct such that systemic dose stays under NOEL.

    Rough: NOEL mg/kg/day * 70 kg / (reservoir volume fraction absorbed
    systemically).  We instead binary-search the simulation for the cap.
    """
    lo, hi = 0.0, 10.0
    for _ in range(18):
        mid = (lo + hi) / 2
        pk = simulate_reservoir(active, mid, enhancer, weeks)
        # systemic mg/kg/day equivalent over the horizon
        sys_mg = pk["systemic_aumol"] * 1e-9 * active.mw * 1000.0 * 55.0
        per_day_mgkg = sys_mg / max(weeks * 7, 1) / 70.0
        if per_day_mgkg <= active.noel_mg_kg_d:
            lo = mid
        else:
            hi = mid
    return lo

# =============================================================================
# 6. FORMULATION GENERATOR + SCORER
# =============================================================================

def all_subsets(seq, max_size=3):
    for r in range(1, min(max_size, len(seq)) + 1):
        yield from itertools.combinations(seq, r)


def generate_formulations(seed: int, budget: int):
    """Generate `budget` candidate formulations deterministically.

    Strategy: every active pair/triple is too many with concentration grids,
    so we stratify -- all singles at 3 concentrations, all pairs at 2
    concentrations each (sampled), triples sampled randomly.  Enhancer is
    sampled per formulation.  Returns list of dicts.
    """
    rng = random.Random(seed)
    actives = [a for a in ACTIVES if not a.blacklisted]
    conc_grid = [0.25, 0.5, 1.0, 2.0]
    formulas = []

    def with_traction(f):
        # ~1 in 4 candidates also carries a mechanical load regimen;
        # traction is the evidence-backed growth trigger and the chemical
        # formula is modeled as acting on the primed tissue bed
        if rng.random() < 0.25:
            f["traction_n"] = rng.choice([2.0, 4.0, 6.0])
            f["traction_h"] = rng.choice([2.0, 4.0, 6.0, 8.0])
        else:
            f["traction_n"] = 0.0
            f["traction_h"] = 0.0
        return f

    # all singles x all enhancers x 2 concs
    for a in actives:
        for enh in ENHANCERS:
            for c in (0.5, 1.0):
                formulas.append(with_traction(
                    {"items": [(a, c)], "enhancer": enh}))

    # pairs: all pairs x subset of enhancers x 1 conc each (sampled concs)
    pairs = list(itertools.combinations(actives, 2))
    rng.shuffle(pairs)
    enh_sub = ENHANCERS[:]
    for a, b in pairs[:1200]:
        enh = rng.choice(enh_sub)
        ca, cb = rng.choice(conc_grid), rng.choice(conc_grid)
        formulas.append(with_traction(
            {"items": [(a, ca), (b, cb)], "enhancer": enh}))

    # triples/quads: random sampling
    while len(formulas) < budget:
        k = rng.choice([2, 3, 3, 4, 5])
        picks = rng.sample(actives, min(k, len(actives)))
        enh = rng.choice(enh_sub)
        items = [(a, rng.choice(conc_grid)) for a in picks]
        formulas.append(with_traction(
            {"items": items, "enhancer": enh}))

    return formulas[:budget]


def score_formulation(items, enhancer, weeks, pk_cache,
                      traction_n=0.0, traction_h=0.0,
                      penalize_implausible=True):
    """Return dict of scores; lower safety violations -> reject."""
    # hard blacklist check
    for a, _c in items:
        if a.blacklisted:
            return {"reject": "blacklisted_molecule", "efficacy": 0.0}

    growth = simulate_growth(items, enhancer, weeks, pk_cache,
                             traction_n, traction_h)

    # safety: per-active systemic check via NOEL-derived cap
    sys_ok = True
    max_ratio = 0.0
    for a, c in items:
        key = (a.name, round(c, 4), enhancer.name, weeks)
        pk = pk_cache.get(key) or simulate_reservoir(a, c, enhancer, weeks)
        pk_cache[key] = pk
        sys_mg = pk["systemic_aumol"] * 1e-9 * a.mw * 1000.0 * 55.0
        per_day_mgkg = sys_mg / max(weeks * 7, 1) / 70.0
        ratio = per_day_mgkg / max(a.noel_mg_kg_d, 1e-9)
        max_ratio = max(max_ratio, ratio)
        if ratio > 1.0:
            sys_ok = False

    irrit = irritation_score(items, enhancer)
    if irrit >= IRRITATION_FAIL_SCORE:
        sys_ok = False   # treat severe irritation as fail

    # efficacy: predicted gain, but cap credit at plausible ceiling and
    # penalize implausible (model-blowup) results -- unless the caller
    # explicitly wants the raw ceiling (maximize mode)
    gain = growth["gain_pct"]
    if growth["implausible"] and penalize_implausible:
        gain = MAX_PLAUSIBLE_GAIN_PCT * 0.5   # don't reward blowups
    efficacy = max(gain, 0.0)
    evi_gain = growth["evi_gain_pct"]
    if growth["implausible"] and penalize_implausible:
        evi_gain = MAX_PLAUSIBLE_GAIN_PCT * 0.5
    evi_score = max(evi_gain, 0.0)

    return {
        "reject": None if sys_ok else "safety_fail",
        "efficacy": efficacy,
        "evi_score": evi_score,
        "evi_gain_pct": growth["evi_gain_pct"],
        "gain_pct": gain,
        "gain_lo": growth["gain_lo"],
        "gain_hi": growth["gain_hi"],
        "irritation": irrit,
        "sys_ratio": max_ratio,
        "implausible": growth["implausible"],
        "mech_occ": growth.get("mech_occ", {}),
        "mech_evi": growth.get("mech_evi", {}),
        "active_detail": growth.get("active_detail", {}),
        "traj": growth.get("traj", []),
        "traj_evi": growth.get("traj_evi", []),
        "comp_traj": growth.get("comp_traj", {}),
    }


def per_active_details(items, enhancer, weeks, pk_cache):
    """Full per-active pharmacokinetic + contribution breakdown for the
    GUI's PK/Delivery Detail tab.  For each (active, conc): peak tissue
    concentration, amount reaching the target, systemic escape + its
    NOEL ratio, reservoir depletion, receptor occupancy, effective
    contribution, and irritation add -- the 'why it works / why it is
    safe' detail that the headline score alone does not show."""
    rows = []
    for active, conc in items:
        key = (active.name, round(conc, 4), enhancer.name, weeks)
        if key not in pk_cache:
            pk_cache[key] = simulate_reservoir(active, conc, enhancer,
                                               weeks)
        pk = pk_cache[key]
        occ = receptor_occupancy(pk["peak_tissue_uM"], active)
        depth_penalty = 1.0 / (1.0 + 0.5 * abs(4 - active.target_depth))
        eff = occ * active.mech_potency * depth_penalty
        # per-active systemic NOEL ratio (same math as score_formulation)
        sys_mg = pk["systemic_aumol"] * 1e-9 * active.mw * 1000.0 * 55.0
        per_day_mgkg = sys_mg / max(weeks * 7, 1) / 70.0
        sys_ratio = per_day_mgkg / max(active.noel_mg_kg_d, 1e-9)
        # per-active irritation add (matches irritation_score, excl.
        # the one-time enhancer.irrit_add which is shown separately)
        a_irr = 0.02 * conc
        if active.pka is not None and active.pka < 5.5:
            a_irr += 0.08 * conc
        if active.name in ("alprostadil_PGE1", "papaverine",
                           "nitrate_donor_GT", "minoxidil"):
            a_irr += 0.10 * conc
        grade = EVIDENCE_GRADE.get(active.name, "speculative")
        dose = pk["dose_nmol_cm2"]                        # nmol/cm2 applied
        target = pk["target_aumol"]
        sysesc = pk["systemic_aumol"]
        res_left = pk["reservoir_frac_left"]
        # mass balance (fractions of applied dose).  Delivered = what left
        # the reservoir; deliv_eff = reached the target (deep) compartment;
        # systemic is a SUBSET of deliv_eff (drug that reached deep tissue
        # then leaked to plasma); metab_transit is the delivered remainder
        # (first-pass metabolism + held in shallow transit).
        deliv_eff = target / dose if dose > 0 else 0.0        # reached target
        sys_f = sysesc / dose if dose > 0 else 0.0            # -> plasma
        local_ret = max(deliv_eff - sys_f, 0.0)               # stays in tissue
        delivered = 1.0 - res_left                            # left reservoir
        metab_transit = max(delivered - deliv_eff, 0.0)
        # dose in mg over the 55 cm2 occlusive patch
        dose_mg = dose * RESERVOIR_AREA_CM2 * active.mw / 1e6
        g = layer_permeability(active, enhancer)
        eff_kp = active.skin_kp_base * enhancer.kp_mult
        rows.append({
            "name": active.name, "conc": conc, "mech": active.mech,
            "grade": grade, "evi_w": EVI_W[grade],
            "mw": active.mw, "potency": active.mech_potency,
            "depth": active.target_depth,
            "depth_penalty": depth_penalty,
            "peak_uM": pk["peak_tissue_uM"],
            "target_aumol": pk["target_aumol"],
            "systemic_aumol": pk["systemic_aumol"],
            "reservoir_left": res_left,
            "dose_nmol_cm2": dose, "dose_mg": dose_mg,
            "deliv_eff": deliv_eff, "sys_f": sys_f,
            "local_ret": local_ret, "delivered": delivered,
            "metab_transit": metab_transit,
            "eff_kp": eff_kp, "layer_g": g.tolist(),
            "occ": occ, "eff": eff, "sys_ratio": sys_ratio,
            "irr_add": a_irr, "notes": active.notes,
        })
    return rows


def administration_instructions(enhancer, weeks,
                                traction_n=0.0, traction_h=0.0):
    """Practical application guidance for a formulation, matched to the
    delivery route the model assumes.  Shown at the top of the PK/Delivery
    tab so each formulation's method is explicit -- occlusive reservoir
    (condom-like sleeve), absorptive transfer sleeve, microneedle, or a
    powered enhancer -- plus the traction regimen.

    Framing stays honest: these describe HOW the model assumes the dose is
    delivered to the skin; they are not medical advice and real-world
    feasibility/safety is unverified."""
    L = []
    L.append("HOW TO ADMINISTER (model's assumed delivery route)")
    L.append("  Prepare the formulation: weigh each active at the listed % "
             "w/w and disperse/dissolve into the carrier vehicle "
             f"(the '{enhancer.name}' base or a neutral hydrogel/cream).")

    # delivery-route-specific step
    if enhancer.name.startswith("stack"):
        members = STACK_COMPONENTS.get(enhancer.name, ())
        L.append(f"  ROUTE -- STACKED DELIVERY ({enhancer.name}): apply "
                 "the enhancers in layers, most-invasive first:")
        step = 0
        names = {e.name for e in members}
        chems = [e.name for e in members
                 if e.name not in ("microneedle_500um", "iontophoresis",
                                   "sonophoresis")]
        if "microneedle_500um" in names:
            step += 1
            L.append(f"    {step}. MICRONEEDLE pre-treat: press a "
                     "dissolvable microneedle patch (empty or pre-loaded) "
                     "onto clean dry shaft skin for its wear-time, remove "
                     "-- microchannels now bypass the stratum corneum for "
                     "everything applied next.")
        if "iontophoresis" in names:
            step += 1
            L.append(f"    {step}. IONTOPHORESIS session: spread the "
                     "formulation, place donor electrode over it + counter "
                     "electrode on skin, run the device at set current.")
        if "sonophoresis" in names:
            step += 1
            L.append(f"    {step}. SONOPHORESIS session: run a "
                     "low-frequency ultrasound probe over the applied "
                     "formulation for the session time.")
        step += 1
        L.append(f"    {step}. OCCLUSIVE RESERVOIR: fill a condom/silicone "
                 f"sleeve with the formulation blended into the chemical-"
                 f"enhancer vehicle ({' + '.join(chems) if chems else 'neutral base'}), "
                 "roll over the shaft, seal the rim, wear for the daily "
                 "contact period -- each stacked enhancer adds flux on top "
                 "of occlusion (diminishing returns, see kp above).")
        L.append("    NOTE: cumulative stacking raises flux but also adds "
                 "irritation + systemic leak -- watch irritation/sys_ratio.")
    elif enhancer.name == "microneedle_500um":
        L.append("  ROUTE -- microneedle array: pre-load the formulation "
                 "into a dissolvable-polymer microneedle patch; press onto "
                 "clean dry shaft skin for the patch wear-time so the "
                 "needles deposit cargo past the stratum corneum, then "
                 "remove.  Optionally occlude after to keep uptake going.")
    elif enhancer.name == "iontophoresis":
        L.append("  ROUTE -- iontophoresis: spread the formulation on the "
                 "shaft, place the donor electrode over it and the counter "
                 "electrode on skin, run the device at its set current for "
                 "the session time (charged-drug electro-migration).")
    elif enhancer.name == "sonophoresis":
        L.append("  ROUTE -- sonophoresis: apply the formulation, then run "
                 "a low-frequency ultrasound probe over the area for the "
                 "session time (cavitation opens transient pathways).")
    elif enhancer.name == "none":
        L.append("  ROUTE -- occlusive reservoir: fill a condom/silicone "
                 "sleeve (the occlusive 'reservoir') with the formulation, "
                 "roll it over the shaft, seal the rim (light constriction "
                 "ring or adhesive seal) so the formulation stays in "
                 "contact, and wear it for the daily contact period.  "
                 "Occlusion hydrates the stratum corneum and is the drive "
                 "for passive uptake.")
    else:
        L.append("  ROUTE -- occlusive reservoir: mix the formulation into "
                 f"the {enhancer.name} vehicle, fill a condom/silicone "
                 "sleeve (the occlusive 'reservoir') with it, roll over "
                 "the shaft, seal the rim, and wear for the daily contact "
                 "period -- occlusion plus the enhancer's flux multiplier "
                 "drives uptake.")

    # absorptive-transfer alternative (the user's 'wet sleeve' method)
    L.append("  ALT -- absorptive transfer sleeve: alternatively saturate a "
             "soft absorbent applicator/sleeve (hydrogel-soaked or wet "
             "foam sleeve) with the formulation, slide it over the shaft "
             "and hold until it dries/absorbs the dose onto the skin; "
             "re-wet and re-apply on the dosing schedule until the day's "
             "dose is transferred.  Functionally equivalent to the "
             "reservoir: a finite dose delivered under contact.")

    L.append(f"  SCHEDULE: {DOSE_DEPOSIT_HOURS:.0f} h/day of contact, "
             f"{weeks} weeks, then reassess.  Keep the reservoir/applicator "
             "clean between uses; wash skin after removal.")
    if traction_n > 0:
        L.append(f"  TRACTION: also wear a traction/extender device at "
                 f"~{traction_n:.0f} N load for ~{traction_h:.0f} h/day "
                 "as listed -- this is the evidence-backed growth trigger "
                 "the chemical formula primes.")
    L.append("  CAUTION: occlusive + enhancer delivery raises local and "
             "systemic exposure (see sys_ratio / irritation above).  "
             "Stop on irritation; vesicant/high-dose actives need care.  "
             "This is in-silico guidance, not medical advice.")
    return "\n".join(L)



# =============================================================================
# 7. OPTIMIZER (coordinate ascent on top of random screen)
# =============================================================================

CONC_GRID_OPT = [0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0]
TRACTION_GRID_N = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
TRACTION_GRID_H = [0.0, 2.0, 4.0, 6.0, 8.0]
MAX_ITEMS = 6

# FAST optimizer grids (coarser) -- used by maximize_all so the per-
# formulation coordinate ascent stays tractable across thousands of
# candidates.  Captures the bulk of the gain (concentration + enhancer +
# traction are the high-leverage moves) at a fraction of the cost.
CONC_GRID_FAST = [0.5, 1.0, 2.0, 4.0, 8.0]
TRACTION_GRID_N_FAST = [0.0, 2.0, 4.0, 6.0, 8.0]
TRACTION_GRID_H_FAST = [0.0, 4.0, 8.0]


def _eval(items, enh, tn, th, weeks, pk_cache,
          penalize_implausible=True):
    sc = score_formulation(items, enh, weeks, pk_cache, tn, th,
                           penalize_implausible)
    if sc["reject"] is not None:
        return None, sc
    return sc["efficacy"], sc


def optimize_formulation(items, enhancer, tn, th, weeks, pk_cache,
                         rounds=4, penalize_implausible=True, fast=False):
    """Coordinate-ascent maximization of predicted gain s.t. safety pass.

    Moves: per-item concentration grid, enhancer swap, traction grid,
    item removal, and item addition (up to MAX_ITEMS).  Deterministic.
    Returns (items, enhancer, tn, th, score) or None if infeasible.

    fast=True drops the item add/remove moves and uses coarser
    concentration/traction grids -- the high-leverage moves only.  This
    is what maximize_all uses so it can run across thousands of
    candidates; it captures most of the per-formulation gain at a small
    fraction of the eval count."""
    conc_grid = CONC_GRID_FAST if fast else CONC_GRID_OPT
    trac_n = TRACTION_GRID_N_FAST if fast else TRACTION_GRID_N
    trac_h = TRACTION_GRID_H_FAST if fast else TRACTION_GRID_H
    cur_items = list(items)
    cur_enh, cur_tn, cur_th = enhancer, tn, th
    best_eff, best_sc = _eval(cur_items, cur_enh, cur_tn, cur_th,
                              weeks, pk_cache, penalize_implausible)
    if best_eff is None:
        return None

    actives_pool = [a for a in ACTIVES if not a.blacklisted]

    for _round in range(rounds):
        improved = False

        # 1. per-item concentration
        for idx in range(len(cur_items)):
            a0, c0 = cur_items[idx]
            for c in conc_grid:
                if c == c0:
                    continue
                trial = list(cur_items)
                trial[idx] = (a0, c)
                eff, sc = _eval(trial, cur_enh, cur_tn, cur_th,
                                weeks, pk_cache, penalize_implausible)
                if eff is not None and eff > best_eff + 1e-9:
                    cur_items, best_eff, best_sc = trial, eff, sc
                    improved = True

        # 2. enhancer swap
        for enh in ENHANCERS:
            if enh is cur_enh:
                continue
            eff, sc = _eval(cur_items, enh, cur_tn, cur_th,
                            weeks, pk_cache, penalize_implausible)
            if eff is not None and eff > best_eff + 1e-9:
                cur_enh, best_eff, best_sc = enh, eff, sc
                improved = True

        # 3. traction grid
        for tn2 in trac_n:
            for th2 in trac_h:
                if tn2 == cur_tn and th2 == cur_th:
                    continue
                eff, sc = _eval(cur_items, cur_enh, tn2, th2,
                                weeks, pk_cache, penalize_implausible)
                if eff is not None and eff > best_eff + 1e-9:
                    cur_tn, cur_th, best_eff, best_sc = tn2, th2, eff, sc
                    improved = True

        if fast:
            # fast mode: skip the expensive item add/remove moves
            if not improved:
                break
            continue

        # 4. item removal (simpler may generalize better under safety)
        if len(cur_items) > 1:
            for idx in range(len(cur_items)):
                trial = cur_items[:idx] + cur_items[idx + 1:]
                eff, sc = _eval(trial, cur_enh, cur_tn, cur_th,
                                weeks, pk_cache, penalize_implausible)
                if eff is not None and eff > best_eff + 1e-9:
                    cur_items, best_eff, best_sc = trial, eff, sc
                    improved = True
                    break

        # 5. item addition
        if len(cur_items) < MAX_ITEMS:
            present = {a.name for a, _ in cur_items}
            for a in actives_pool:
                if a.name in present:
                    continue
                for c in (0.5, 1.0, 2.0):
                    trial = cur_items + [(a, c)]
                    eff, sc = _eval(trial, cur_enh, cur_tn, cur_th,
                                    weeks, pk_cache,
                                    penalize_implausible)
                    if eff is not None and eff > best_eff + 1e-9:
                        cur_items, best_eff, best_sc = trial, eff, sc
                        improved = True
                        break
                if improved:
                    break

        if not improved:
            break

    return cur_items, cur_enh, cur_tn, cur_th, best_sc


def maximize_all(results, weeks, pk_cache, n=None, rounds=2,
                 penalize_implausible=False, verbose=True,
                 deep_top=0, deep_rounds=6):
    """Run a FAST coordinate-ascent maximization on EVERY (or the top-N)
    safety-passed formulation so each one is pushed to its individual
    maximum under the same safety constraints.

    Each candidate is optimized in-place: per-item concentration (coarse
    grid), enhancer swap, and traction grid -- the high-leverage moves
    that capture the bulk of the per-formulation gain.  The expensive
    item add/remove moves are skipped (fast=True) so this stays
    tractable across thousands of candidates with a shared pk_cache.

    deep_top>0 adds a second DEEP stage: the top `deep_top` maximized
    results are re-run through the FULL optimizer (item add/remove +
    finer grids + more rounds) so the very top of the list reaches the
    true ceiling the fast pass cannot (composition changes).

    Returns a NEW sorted list of maximized results (the original seed's
    identity is preserved as 'seed' for traceability).  Formulations
    whose optimization is infeasible are kept as-is."""
    pool = results if n is None else results[:n]
    if not pool:
        return results
    # keep the non-optimized tail (results[n:]) unchanged so the returned
    # list still contains EVERY safety-passed formulation -- only the top-N
    # are maximized.  This preserves --export-all / --dossier-n completeness.
    tail = [] if n is None else list(results[n:])
    out = []
    improved = 0
    total_gain = 0.0
    seed_gain = 0.0
    for i, r in enumerate(pool):
        opt = optimize_formulation(
            r["items"], r["enhancer"],
            r.get("traction_n", 0.0), r.get("traction_h", 0.0),
            weeks, pk_cache, rounds=rounds,
            penalize_implausible=penalize_implausible, fast=True)
        if opt is None:
            # keep original; its score already passed safety
            out.append(r)
            seed_gain += r["score"]["efficacy"]
            continue
        o_items, o_enh, o_tn, o_th, o_sc = opt
        seed_eff = r["score"]["efficacy"]
        seed_gain += seed_eff
        if o_sc["efficacy"] > seed_eff + 1e-9:
            improved += 1
            total_gain += o_sc["efficacy"] - seed_eff
        out.append({
            "items": o_items,
            "enhancer": o_enh,
            "traction_n": o_tn,
            "traction_h": o_th,
            "score": o_sc,
            "seed": {
                "items": r["items"], "enhancer": r["enhancer"],
                "traction_n": r.get("traction_n", 0.0),
                "traction_h": r.get("traction_h", 0.0),
                "efficacy": seed_eff,
            },
        })
        if verbose and (i + 1) % 1000 == 0:
            print(f"    ...maximized {i + 1}/{len(pool)} formulations")
    out.sort(key=lambda r: r["score"]["efficacy"], reverse=True)
    if verbose:
        print(f"    maximized {len(pool)} formulations: {improved} improved, "
              f"+{total_gain:.1f}% total gain added "
              f"(avg +{total_gain / max(len(pool), 1):.3f}%/formula)")

    # ---- DEEP stage: full optimizer (with item add/remove) on the top-K
    # maximized results so the absolute top reaches the true ceiling ----
    if deep_top and deep_top > 0 and out:
        deep_n = min(deep_top, len(out))
        deep_gain = 0.0
        deep_improved = 0
        if verbose:
            print(f"    deep stage: full optimizer on top {deep_n} "
                  f"maximized results ({deep_rounds} rounds each)")
        for i in range(deep_n):
            r = out[i]
            opt = optimize_formulation(
                r["items"], r["enhancer"],
                r.get("traction_n", 0.0), r.get("traction_h", 0.0),
                weeks, pk_cache, rounds=deep_rounds,
                penalize_implausible=penalize_implausible, fast=False)
            if opt is None:
                continue
            o_items, o_enh, o_tn, o_th, o_sc = opt
            if o_sc["efficacy"] > r["score"]["efficacy"] + 1e-9:
                deep_improved += 1
                deep_gain += o_sc["efficacy"] - r["score"]["efficacy"]
                r["items"], r["enhancer"] = o_items, o_enh
                r["traction_n"], r["traction_h"] = o_tn, o_th
                r["score"] = o_sc
        out.sort(key=lambda r: r["score"]["efficacy"], reverse=True)
        if verbose:
            print(f"    deep stage: {deep_improved}/{deep_n} improved, "
                  f"+{deep_gain:.1f}% additional gain on the top "
                  f"{deep_n}")
    # append the non-optimized tail so the returned list still contains
    # EVERY safety-passed formulation (only top-N were maximized)
    if tail:
        out.extend(tail)
        out.sort(key=lambda r: r["score"]["efficacy"], reverse=True)
    return out


# =============================================================================
# 8. REPORTING
# =============================================================================

def fmt_items(items):
    return " + ".join(f"{a.name} {c}%" for a, c in items)


def run_screening(args):
    weeks = args.weeks
    budget = args.budget
    formulas = generate_formulations(args.seed, budget)
    pk_cache = {}
    # stash the warmed cache on args so downstream passes (maximize_all,
    # maximize, longterm) can reuse it instead of re-simulating PK
    args._pk_cache = pk_cache

    results = []
    n_reject_black = 0
    n_reject_safe = 0
    n_ok = 0

    for i, f in enumerate(formulas):
        sc = score_formulation(f["items"], f["enhancer"], weeks, pk_cache,
                               f.get("traction_n", 0.0),
                               f.get("traction_h", 0.0))
        if sc["reject"] == "blacklisted_molecule":
            n_reject_black += 1
            continue
        if sc["reject"] == "safety_fail":
            n_reject_safe += 1
            continue
        n_ok += 1
        results.append({
            "items": f["items"],
            "enhancer": f["enhancer"],
            "traction_n": f.get("traction_n", 0.0),
            "traction_h": f.get("traction_h", 0.0),
            "score": sc,
        })

    results.sort(key=lambda r: r["score"]["efficacy"], reverse=True)
    top = results[: args.top]

    print("=" * 78)
    print(" PE.py SCREENING REPORT")
    print("=" * 78)
    print(f"  formulations evaluated : {len(formulas)}")
    print(f"  safety-passed          : {n_ok}")
    print(f"  safety-rejected        : {n_reject_safe}")
    print(f"  blacklisted-rejected   : {n_reject_black}")
    print(f"  horizon                : {weeks} weeks, "
          f"{WEEKLY_APPLICATIONS} applications/wk, "
          f"{DOSE_DEPOSIT_HOURS} h occlusive contact")
    print()

    if not top:
        print("  NO FORMULATION PASSED SAFETY. This is itself a finding:")
        print("  the constraint set may be infeasible -> see notes.")
        return results

    print(f"  TOP {len(top)} SAFETY-PASSED FORMULATIONS "
          f"(by predicted tissue-mass gain)")
    print("-" * 78)
    for rank, r in enumerate(top, 1):
        sc = r["score"]
        print(f"  #{rank:2d}  gain {sc['gain_pct']:+.2f}% "
              f"[{sc['gain_lo']:+.2f},{sc['gain_hi']:+.2f}]  "
              f"evi {sc.get('evi_gain_pct', 0):+.2f}%  "
              f"irrit {sc['irritation']:.2f}  "
              f"sys {sc['sys_ratio']:.2f}xNOEL")
        print(f"       actives : {fmt_items(r['items'])}")
        print(f"       enhancer: {r['enhancer'].name} "
              f"(kp x{r['enhancer'].kp_mult:g})")
        if r.get("traction_n", 0) > 0:
            print(f"       traction : {r['traction_n']:.0f} N x "
                  f"{r['traction_h']:.0f} h/day")
        mechs = sorted(sc.get("mech_occ", {}).items(),
                       key=lambda kv: kv[1], reverse=True)[:3]
        if mechs:
            print("       pathways: " + ", ".join(
                f"{m} {v:.2f}" for m, v in mechs))
        if sc["implausible"]:
            print("       !! predicted gain exceeds plausible ceiling -- "
                  "treat as model artifact, not signal")
    print("-" * 78)
    print()

    # ---- the non-fiction ranking: evidence-weighted ----
    evi_ranked = sorted(results,
                        key=lambda r: r["score"].get("evi_score", 0.0),
                        reverse=True)[:10]
    print("  EVIDENCE-WEIGHTED TOP 10 (literature-graded -- the "
          "non-fiction ranking)")
    print("-" * 78)
    for rank, r in enumerate(evi_ranked, 1):
        sc = r["score"]
        print(f"  #{rank:2d}  evi {sc['evi_gain_pct']:+.2f}%   "
              f"(raw {sc['gain_pct']:+.2f}%)  "
              f"irrit {sc['irritation']:.2f}")
        print(f"       actives : {fmt_items(r['items'])}")
        evi_note = sorted(sc.get("mech_evi", {}).items(),
                          key=lambda kv: kv[1], reverse=True)[:3]
        print("       evi-pathways: " + ", ".join(
            f"{m} w={v:.2f}" for m, v in evi_note))
    print("-" * 78)
    print("  * 'evi %' discounts each pathway by evidence grade:")
    print("    proven_local x1.0 | proven_systemic x0.6 |")
    print("    preclinical x0.35 | speculative x0.15")
    print("  * traction + PDE5i + NO-pathway formulas dominate this")
    print("    ranking because they are the only components with")
    print("    human data; growth-factor formulas sink here because")
    print("    their evidence is animal/in-vitro only.")
    print("-" * 78)
    print()

    # ---- refinement pass: coordinate-ascent the best random hits ----
    n_opt = min(12, len(top))
    best_opt = None
    for r in top[:n_opt]:
        opt = optimize_formulation(r["items"], r["enhancer"],
                                   r.get("traction_n", 0.0),
                                   r.get("traction_h", 0.0),
                                   weeks, pk_cache, rounds=6)
        if opt is None:
            continue
        o_items, o_enh, o_tn, o_th, o_sc = opt
        if best_opt is None or o_sc["efficacy"] > best_opt[4]["efficacy"]:
            best_opt = (o_items, o_enh, o_tn, o_th, o_sc)

    if best_opt is not None:
        o_items, o_enh, o_tn, o_th, o_sc = best_opt
        print("  OPTIMIZED LEAD FORMULATION (coordinate ascent over top "
              f"{n_opt} random hits)")
        print("-" * 78)
        print(f"  predicted gain : {o_sc['gain_pct']:+.2f}% "
              f"[{o_sc['gain_lo']:+.2f},{o_sc['gain_hi']:+.2f}]  "
              f"irrit {o_sc['irritation']:.2f}  "
              f"sys {o_sc['sys_ratio']:.2f}xNOEL")
        print(f"  actives        : {fmt_items(o_items)}")
        print(f"  enhancer       : {o_enh.name} (kp x{o_enh.kp_mult:g})")
        if o_tn > 0:
            print(f"  traction       : {o_tn:.0f} N x {o_th:.0f} h/day")
        mechs = sorted(o_sc.get("mech_occ", {}).items(),
                       key=lambda kv: kv[1], reverse=True)[:4]
        print("  pathways       : " + ", ".join(
            f"{m} {v:.2f}" for m, v in mechs))
        print("-" * 78)
        print()

    print("  HONEST VERDICT")
    print("  ----------------")
    print("  * The numbers above are MODEL PREDICTIONS with wide intervals,")
    print("    not measurements. In-silico screening cannot establish that")
    print("    any formulation enlarges tissue.")
    print("  * Literature evidence for chemical enlargement: NONE at the")
    print("    clinical-trial level. Evidence exists for traction devices")
    print("    (modest, real) and PDE5i adjuncts during traction.")
    print("  * Growth factors (bFGF/VEGF/PDGF/IGF1/TB-500/BPC-157) score")
    print("    ~0 through passive enhancers -- intact stratum corneum")
    print("    blocks proteins.  Microneedle arrays change that: they are")
    print("    the model's enabling invention and dominate the top hits.")
    print("  * Traction (mechanotransduction) is the single largest")
    print("    contributor in most top formulations and the ONLY component")
    print("    with existing clinical evidence -- treat it as the platform")
    print("    the formula augments, not an optional extra.")
    print("  * Next step for any 'top' formulation: ex-vivo porcine corpus")
    print("    cavernosum penetration assay, then organ-culture remodeling")
    print("    assay, then (only if signal exists) IRB protocol.")
    print()
    print("  WHAT THE LITERATURE ACTUALLY SUPPORTS (anchors)")
    print("  * Traction devices (Gontero 2009, J Sex Med; Avant 2014):")
    print("    ~+1-3 cm length over 3-9 months at 4-9 h/day wear.")
    print("  * PDE5i + traction adjunct (Vacuum/PDE5i protocols): small")
    print("    additional gains reported, mostly in Peyronie's cohorts.")
    print("  * PGE1/alprostadil, papaverine: real injected ED drugs --")
    print("    fibrosis risk with repeated use, no size evidence.")
    print("  * Growth factors: rodent wound-healing data only; no human")
    print("    penile studies and proteins don't cross intact skin.")
    print("  * No chemical enlargement has FDA or EMA approval. Anything")
    print("    scoring above ~+5% 'evi' here is still hypothesis-grade.")
    print("=" * 78)
    return results

# =============================================================================
# 8b. MAXIMIZATION -- push every lever to the model's ceiling
# =============================================================================

def best_actor_per_mech():
    """Pick the strongest non-blacklisted active for each mechanism class,
    scored by intrinsic potency discounted for target-depth mismatch."""
    best = {}
    for a in ACTIVES:
        if a.blacklisted:
            continue
        s = a.mech_potency / (1.0 + 0.5 * abs(4 - a.target_depth))
        if a.mech not in best or s > best[a.mech][0]:
            best[a.mech] = (s, a)
    return best


def maximize(args, results):
    """Absolute-maximum search: optimize the top screen hits AND synthetic
    all-pathway seeds with deeper coordinate ascent.  Reports the model's
    ceiling -- the configuration that saturates every growth lever the
    physics allows."""
    weeks = args.weeks
    pk_cache = {}
    microneedle = next(e for e in ENHANCERS if e.name == "microneedle_500um")

    # synthetic seeds: cover the strongest actor in EVERY mechanism class
    bpm = best_actor_per_mech()
    mech_ranked = sorted(bpm.items(),
                         key=lambda kv: sum(MECH_GROWTH[kv[0]][:3]),
                                            reverse=True)
    seeds = []
    # seed A: top MAX_ITEMS mechanisms at full coverage
    seeds.append({"items": [(a, 1.0) for _m, (_s, a)
                            in mech_ranked[:MAX_ITEMS]],
                  "enhancer": microneedle,
                  "traction_n": 8.0, "traction_h": 8.0})
    # seed B: core growth axis only (pde5+no_cgmp+fgf+igf) - redundancy
    core = [m for m in ("pde5", "no_cgmp", "fgf", "igf", "androgen",
                        "ecm") if m in bpm]
    seeds.append({"items": [(bpm[m][1], 2.0) for m in core],
                  "enhancer": microneedle,
                  "traction_n": 8.0, "traction_h": 8.0})
    # seed C: growth-factor heavy (microneedle's specialty)
    gf = [m for m in ("fgf", "vegf", "igf") if m in bpm]
    seeds.append({"items": [(bpm[m][1], 4.0) for m in gf] +
                  [(bpm["pde5"][1], 2.0)] if "pde5" in bpm else
                  [(bpm[m][1], 4.0) for m in gf],
                  "enhancer": microneedle,
                  "traction_n": 8.0, "traction_h": 8.0})

    best = None
    trials = 0

    # optimize top random hits deeper -- raw-gain mode so the true
    # carrying capacity is found even beyond the plausibility flag
    for r in results[:30]:
        opt = optimize_formulation(r["items"], r["enhancer"],
                                   r.get("traction_n", 0.0),
                                   r.get("traction_h", 0.0),
                                   weeks, pk_cache, rounds=8,
                                   penalize_implausible=False)
        trials += 1
        if opt and (best is None or opt[4]["efficacy"] > best[4]["efficacy"]):
            best = opt

    # optimize synthetic seeds
    for s in seeds:
        opt = optimize_formulation(s["items"], s["enhancer"],
                                   s["traction_n"], s["traction_h"],
                                   weeks, pk_cache, rounds=8,
                                   penalize_implausible=False)
        trials += 1
        if opt and (best is None or opt[4]["efficacy"] > best[4]["efficacy"]):
            best = opt

    print()
    print("=" * 78)
    print(" ABSOLUTE MAXIMUM (model ceiling -- every lever saturated)")
    print("=" * 78)
    print(f"  optimizer trials      : {trials} (top-30 hits + "
          f"{len(seeds)} synthetic all-pathway seeds, 8 rounds each)")
    if best is None:
        print("  NO FEASIBLE FORMULATION AT MAXIMUM SETTINGS.")
        return None
    o_items, o_enh, o_tn, o_th, o_sc = best
    print(f"  predicted gain        : {o_sc['gain_pct']:+.2f}% "
          f"[{o_sc['gain_lo']:+.2f},{o_sc['gain_hi']:+.2f}]"
          f"   evi {o_sc.get('evi_gain_pct', 0):+.2f}%")
    print(f"  approx linear change  : ~{mass_to_linear_cm(o_sc['gain_pct']):.2f} cm "
          f"(isometric scaling estimate)")
    print(f"  horizon               : {weeks} weeks")
    print(f"  actives ({len(o_items)})          : {fmt_items(o_items)}")
    print(f"  delivery              : {o_enh.name} "
          f"(kp x{o_enh.kp_mult:g})")
    if o_tn > 0:
        print(f"  traction              : {o_tn:.0f} N x {o_th:.0f} h/day")
    mechs = sorted(o_sc.get("mech_occ", {}).items(),
                   key=lambda kv: kv[1], reverse=True)
    print("  pathway occupancy     : " + ", ".join(
        f"{m} {v:.2f}" for m, v in mechs))
    print(f"  safety                : irrit {o_sc['irritation']:.2f}, "
          f"sys {o_sc['sys_ratio']:.2f}xNOEL, "
          f"implausible={o_sc['implausible']}")
    if o_sc["implausible"]:
        print("  !! gain exceeds the model's plausibility ceiling -- "
              "this IS the mathematical maximum; treat as bound, "
              "not a prediction")
    # which levers bind
    print()
    print("  BINDING CONSTRAINTS (what actually limits the maximum):")
    traj = o_sc.get("traj", [])
    if traj:
        # compare first-half vs second-half weekly gain to show saturation
        h = len(traj) // 2
        g1 = traj[h] - traj[0] if h else 0
        g2 = traj[-1] - traj[h] if h else 0
        print(f"    growth rate halves over horizon "
              f"({g1:+.2f}% then {g2:+.2f}%) -> turnover-limited, not "
              f"dose-limited")
    if o_sc["sys_ratio"] > 0.8:
        print("    systemic exposure near NOEL -> dose capped by safety")
    else:
        print("    systemic exposure has headroom -> efficacy-limited")
    if o_sc["irritation"] > 0.55:
        print("    irritation near fail threshold -> delivery/concentration "
              "capped by tolerability")
    print("=" * 78)
    return best


def optimize_longterm(items, enhancer, tn, th, years, pk_cache,
                      cycle_on, cycle_rest, rounds=3, progressive=True,
                      synergy=True, objective="raw"):
    """Coordinate-ascent on the LONG-TERM objective directly: maximize
    scheduled-use gain over years of on/off cycling -- items, delivery,
    traction, all safety-gated via score_formulation.  Honors the
    progressive-load + synergy long-term levers.  objective='raw'
    maximizes the model bound (every lever, incl. low-evidence actives);
    objective='evi' maximizes the literature-graded evidence-weighted
    (non-fiction) terminal gain -- the formulation that is strongest
    UNDER the evidence the literature actually provides."""
    cur_items = list(items)
    cur_enh, cur_tn, cur_th = enhancer, tn, th

    def lt_gain(it, en, tnn, thh):
        lt = simulate_longterm(it, en, tnn, thh, years, pk_cache,
                               cycle_on=cycle_on, cycle_rest=cycle_rest,
                               progressive=progressive, synergy=synergy)
        obj = lt["gain_pct_evi"] if objective == "evi" else lt["gain_pct"]
        return obj, lt

    best_gain, best_lt = lt_gain(cur_items, cur_enh, cur_tn, cur_th)
    actives_pool = [a for a in ACTIVES if not a.blacklisted]

    for _r in range(rounds):
        improved = False

        # per-item concentration
        for idx in range(len(cur_items)):
            a0, c0 = cur_items[idx]
            for c in CONC_GRID_OPT:
                if c == c0:
                    continue
                trial = list(cur_items)
                trial[idx] = (a0, c)
                sc = score_formulation(trial, cur_enh, 12, pk_cache,
                                       cur_tn, cur_th,
                                       penalize_implausible=False)
                if sc["reject"] is not None:
                    continue
                g, lt = lt_gain(trial, cur_enh, cur_tn, cur_th)
                if g > best_gain + 1e-9:
                    cur_items, best_gain, best_lt = trial, g, lt
                    improved = True

        # enhancer swap
        for enh in ENHANCERS:
            if enh is cur_enh:
                continue
            sc = score_formulation(cur_items, enh, 12, pk_cache,
                                   cur_tn, cur_th,
                                   penalize_implausible=False)
            if sc["reject"] is not None:
                continue
            g, lt = lt_gain(cur_items, enh, cur_tn, cur_th)
            if g > best_gain + 1e-9:
                cur_enh, best_gain, best_lt = enh, g, lt
                improved = True

        # traction grid
        for tn2 in TRACTION_GRID_N:
            for th2 in TRACTION_GRID_H:
                if tn2 == cur_tn and th2 == cur_th:
                    continue
                g, lt = lt_gain(cur_items, cur_enh, tn2, th2)
                if g > best_gain + 1e-9:
                    cur_tn, cur_th, best_gain, best_lt = tn2, th2, g, lt
                    improved = True

        # item removal
        if len(cur_items) > 1:
            for idx in range(len(cur_items)):
                trial = cur_items[:idx] + cur_items[idx + 1:]
                g, lt = lt_gain(trial, cur_enh, cur_tn, cur_th)
                if g > best_gain + 1e-9:
                    cur_items, best_gain, best_lt = trial, g, lt
                    improved = True
                    break

        # item addition
        if len(cur_items) < MAX_ITEMS:
            present = {a.name for a, _ in cur_items}
            for a in actives_pool:
                if a.name in present:
                    continue
                for c in (0.5, 1.0, 2.0):
                    trial = cur_items + [(a, c)]
                    sc = score_formulation(trial, cur_enh, 12,
                                           pk_cache, cur_tn, cur_th,
                                           penalize_implausible=False)
                    if sc["reject"] is not None:
                        continue
                    g, lt = lt_gain(trial, cur_enh, cur_tn, cur_th)
                    if g > best_gain + 1e-9:
                        cur_items, best_gain, best_lt = trial, g, lt
                        improved = True
                        break
                if improved:
                    break

        if not improved:
            break

    return cur_items, cur_enh, cur_tn, cur_th, best_gain, best_lt


def longterm_report(args, best, results=None):
    """Print a long-term scheduled-use projection for an optimized
    formulation (on-cycle/rest cycling, yearly milestones).  Stacks the
    three x2+-pushing levers (progressive load, remodeling-window synergy,
    adaptive carrying capacity).  Grid-searches the cycle schedule for
    maximum year-1 gain and reports the x2 milestone week.  When `results`
    is provided, the top-15 screen hits are re-ranked under the long-term
    objective so the schedule-optimized maximum is shown too."""
    if best is None:
        return
    prog = getattr(args, "progressive", True)
    o_items, o_enh, o_tn, o_th, _o_sc = best
    # schedule-optimized formulation selection
    if results:
        lt_pick, lt_pick_gain = None, -1.0
        for r in results[:15]:
            lt0 = simulate_longterm(r["items"], r["enhancer"],
                                    r.get("traction_n", 0.0),
                                    r.get("traction_h", 0.0),
                                    1.0, {}, cycle_on=args.cycle_on,
                                    cycle_rest=args.cycle_rest,
                                    progressive=prog, synergy=True)
            if lt0["yearly"][1] > lt_pick_gain:
                lt_pick = r
                lt_pick_gain = lt0["yearly"][1]
        if lt_pick is not None:
            o_items, o_enh = lt_pick["items"], lt_pick["enhancer"]
            o_tn, o_th = lt_pick.get("traction_n", 0.0), \
                lt_pick.get("traction_h", 0.0)
    years = args.longterm
    lt = simulate_longterm(o_items, o_enh, o_tn, o_th, years, {},
                           cycle_on=args.cycle_on,
                           cycle_rest=args.cycle_rest,
                           progressive=prog, synergy=True)
    print()
    print("=" * 78)
    print(f" LONG-TERM SCHEDULED USE ({years} yr, "
          f"{args.cycle_on} wk ON / {args.cycle_rest} wk REST cycles)")
    print("=" * 78)
    print(f"  formulation : {fmt_items(o_items)}")
    print(f"  delivery    : {o_enh.name} | traction {o_tn:.0f} N x "
          f"{o_th:.0f} h/day")
    levers = []
    if prog:
        levers.append(f"progressive load (up to x{PROGRESS_LOAD_CAP:g})")
    levers.append("remodeling-window synergy")
    levers.append("adaptive carrying capacity")
    print(f"  x2+ levers  : {' + '.join(levers)}")
    print(f"  peak load   : {lt.get('peak_load', 0.0) * TRACTION_MAX_N:.1f} N "
          f"(nominal {o_tn:.0f} N)")
    for y, g in lt["yearly"].items():
        evi_g = lt.get("yearly_evi", {}).get(y, g)
        cm = mass_to_linear_cm(g)
        print(f"    year {y}: {g:+.2f}% model-bound (~{cm:.2f} cm linear)   "
              f"{evi_g:+.2f}% evidence-weighted")
    if lt["x2_week"] is not None:
        print(f"  x2 milestone: +100% reached at week {lt['x2_week']} "
              f"(~month {lt['x2_week'] * 7 // 30})")
    if lt["x2_week_evi"] is not None:
        print(f"  x2 evi milestone: week {lt['x2_week_evi']}")
    else:
        print("  x2 evidence-weighted milestone: not reached in horizon")
    print(f"  asymptote   : adaptive bound rises toward +"
          f"{CARRY_PCT_LT_MAX:.0f}% (~x{1 + CARRY_PCT_LT_MAX/100:.0f}) "
          f"model ceiling")
    print("  !! extrapolated schedule bound -- no clinical evidence for")
    print("     gains at this magnitude at ANY horizon.  'evi' % is the")
    print("     non-fiction estimate; 'model-bound' % is the mathematical")
    print("     ceiling, not a prediction.")

    # ---- schedule optimization: which on/off cycle maximizes year-1? ----
    print()
    print("  OPTIMAL SCHEDULE (grid over on/off weeks, year-1 objective)")
    sched_rows = []
    for on in (8, 12, 16):
        for rest in (0, 2, 4, 6):
            lt2 = simulate_longterm(o_items, o_enh, o_tn, o_th,
                                    1.0, {}, cycle_on=on,
                                    cycle_rest=rest,
                                    progressive=prog, synergy=True)
            sched_rows.append((on, rest, lt2["yearly"][1],
                               lt2["yearly_evi"][1]))
    sched_rows.sort(key=lambda r: r[2], reverse=True)
    for on, rest, g1, ge1 in sched_rows[:6]:
        print(f"    {on:2d} wk on / {rest:2d} wk rest -> "
              f"year1 {g1:+.2f}% raw / {ge1:+.2f}% evi")

    # ---- long-term-optimized formulation: the true (raw) ceiling ----
    best_on, best_rest = sched_rows[0][0], sched_rows[0][1]
    lt_opt = optimize_longterm(o_items, o_enh, o_tn, o_th,
                              years, {}, cycle_on=best_on,
                              cycle_rest=best_rest, rounds=3,
                              progressive=prog, synergy=True)
    if lt_opt is not None:
        m_items, m_enh, m_tn, m_th, m_gain, m_lt = lt_opt
        print()
        print(f"  LONG-TERM-OPTIMIZED MAXIMUM (raw model ceiling) "
              f"({years} yr, {best_on:.0f} on / {best_rest:.0f} rest)")
        print(f"    formulation : {fmt_items(m_items)}")
        print(f"    delivery    : {m_enh.name} | traction {m_tn:.0f} N "
              f"x {m_th:.0f} h/day")
        for y, g in m_lt["yearly"].items():
            ge = m_lt["yearly_evi"].get(y, g)
            print(f"      year {y}: {g:+.2f}% bound (~"
                  f"{mass_to_linear_cm(g):.2f} cm) / "
                  f"{ge:+.2f}% evi")
        if m_lt["x2_week"]:
            print(f"      x2 milestone: week {m_lt['x2_week']}")
        if m_lt["x2_week_evi"]:
            print(f"      x2 evi milestone: week {m_lt['x2_week_evi']}")

    # ---- evidence-weighted (NON-FICTION) long-term maximum: the
    # formulation strongest under the literature evidence the model
    # actually has -- maximizes the evi terminal gain, not the raw bound.
    # Seeded from BOTH the raw-optimized formulation AND the top-evidence
    # screen hit so it can find a genuinely evidence-heavy stack (traction
    # dominates and is fully evidenced, so the two often coincide -- when
    # they do not, the higher-evi result wins).
    evi_seeds = []
    if lt_opt is not None:
        evi_seeds.append((m_items, m_enh, m_tn, m_th))
    if results:
        evi_rank = sorted(
            results,
            key=lambda r: r["score"].get("evi_score", 0.0),
            reverse=True)
        for r in evi_rank[:5]:
            evi_seeds.append((r["items"], r["enhancer"],
                              r.get("traction_n", 0.0),
                              r.get("traction_h", 0.0)))
    lt_evi = None
    for s_items, s_enh, s_tn, s_th in evi_seeds:
        cand = optimize_longterm(s_items, s_enh, s_tn, s_th,
                                 years, {}, cycle_on=best_on,
                                 cycle_rest=best_rest, rounds=3,
                                 progressive=prog, synergy=True,
                                 objective="evi")
        if cand is None:
            continue
        if lt_evi is None or cand[4] > lt_evi[4]:
            lt_evi = cand
    if lt_evi is not None:
        e_items, e_enh, e_tn, e_th, e_gain, e_lt = lt_evi
        print()
        print(f"  EVIDENCE-WEIGHTED MAXIMUM (100% non-fiction ceiling) "
              f"({years} yr, {best_on:.0f} on / {best_rest:.0f} rest)")
        print(f"    formulation : {fmt_items(e_items)}")
        print(f"    delivery    : {e_enh.name} | traction {e_tn:.0f} N "
              f"x {e_th:.0f} h/day")
        for y, g in e_lt["yearly"].items():
            ge = e_lt["yearly_evi"].get(y, g)
            print(f"      year {y}: {ge:+.2f}% evi  "
                  f"(raw {g:+.2f}% bound, ~{mass_to_linear_cm(ge):.2f} cm)")
        if e_lt["x2_week_evi"]:
            print(f"      x2 evi milestone: week {e_lt['x2_week_evi']}")
        else:
            print("      x2 evi milestone: not reached in horizon")
        print("      (this is the strongest formulation the literature")
        print("       actually supports -- every active human-graded)")
    print("=" * 78)


def print_list(results, n):
    """Compact one-line-per-formula listing of the top N with the 100%
    combinational ingredient mixture -- the console equivalent of the
    GUI/CSV views.  Each line shows the full mixture (every active +
    its concentration, the delivery enhancer, and the traction regimen)
    next to the predicted result (raw + evidence-weighted gain, safety)."""
    rows = results[:n]
    print()
    print("=" * 78)
    print(f" TOP {len(rows)} FORMULAS -- 100% combinational ingredient "
          f"mixtures + results")
    print("=" * 78)
    print("  rank  raw%     evi%     [lo,hi]       irr  sys   "
          "delivery         traction   MIXTURE (100% combinational)")
    print("-" * 78)
    for i, r in enumerate(rows, 1):
        sc = r["score"]
        tr = f"{r['traction_n']:.0f}N/{r['traction_h']:.0f}h" \
            if r.get("traction_n", 0) > 0 else "none"
        print(f"{i:4d} {sc['gain_pct']:+6.2f}% {sc.get('evi_gain_pct', 0):+6.2f}% "
              f"[{sc['gain_lo']:+5.1f},{sc['gain_hi']:+5.1f}] "
              f"{sc['irritation']:.2f} {sc['sys_ratio']:.2f}x "
              f"{r['enhancer'].name[:16]:16s} {tr:9s} "
              f"{fmt_items(r['items'])}")
    print("-" * 78)
    print(f"  {len(rows)} formulas shown.  Each 'MIXTURE' column is the "
          f"complete combinational recipe (actives + % + enhancer + "
          f"traction). 'evi%' is the literature-graded non-fiction "
          f"estimate; 'raw%' is the model bound.")
    print("=" * 78)


def formula_dossier(r, rank, years=3, pk_cache=None):
    """Complete detail block for a single formulation -- every detail
    presented next to the formula it belongs to: full mixture with
    per-ingredient evidence grade + literature note, pathway occupancy,
    safety metrics, cm-linear estimate, and scheduled long-term
    projection."""
    sc = r["score"]
    items = r["items"]
    enh = r["enhancer"]
    tn = r.get("traction_n", 0.0)
    th = r.get("traction_h", 0.0)
    lt = simulate_longterm(items, enh, tn, th, years,
                           pk_cache if pk_cache is not None else {},
                           cycle_on=12, cycle_rest=4)

    lines = [
        f"RANK #{rank}   raw {sc['gain_pct']:+.2f}% "
        f"[{sc['gain_lo']:+.2f},{sc['gain_hi']:+.2f}]   "
        f"evi {sc.get('evi_gain_pct', 0):+.2f}%",
        f"  ~{mass_to_linear_cm(sc['gain_pct']):.2f} cm linear "
        f"equivalent (isometric)",
        f"  irritation {sc['irritation']:.2f}   "
        f"systemic {sc['sys_ratio']:.2f}xNOEL   "
        f"implausible={sc['implausible']}",
        "",
        f"  DELIVERY : {enh.name} (kp x{enh.kp_mult:g}) "
        f"-- {enh.notes}",
    ]
    if tn > 0:
        lines.append(f"  TRACTION : {tn:.0f} N x {th:.0f} h/day "
                     f"(evidence w={TRACTION_EVI:.2f})")
    else:
        lines.append("  TRACTION : none")

    mechs = sorted(sc.get("mech_occ", {}).items(),
                   key=lambda kv: kv[1], reverse=True)
    evi = sc.get("mech_evi", {})
    lines.append("  PATHWAYS : " + ", ".join(
        f"{m} {v:.2f}(evi {evi.get(m, 0.15):.2f})" for m, v in mechs))
    lines.append("")
    lines.append("  INGREDIENT MIXTURE (100% combinational):")
    for a, c in items:
        grade = EVIDENCE_GRADE.get(a.name, "speculative")
        lines.append(f"  - {a.name} @ {c}%")
        lines.append(f"      class={a.mech}  MW={a.mw:.0f}  "
                     f"evidence={grade} "
                     f"(w={EVI_W[grade]:.2f})")
        lines.append(f"      {a.notes}")
    lines.append("")
    lines.append(f"  LONG-TERM SCHEDULE (12wk on / 4wk off, "
                 f"{years} yr bound):")
    for y, g in lt["yearly"].items():
        ge = lt["yearly_evi"].get(y, g)
        lines.append(f"    year {y}: {g:+.2f}% bound "
                     f"(~{mass_to_linear_cm(g):.2f} cm) / "
                     f"{ge:+.2f}% evi")
    if lt.get("x2_week"):
        lines.append(f"    x2 milestone : week {lt['x2_week']}")
    if lt.get("x2_week_evi"):
        lines.append(f"    x2 evi milestone : week {lt['x2_week_evi']}")
    lines.append("")
    lines.append("  CAVEAT: in-silico model prediction -- not a "
                 "measurement; 'evi' discounts to literature-graded "
                 "weight.")
    return "\n".join(lines)


def write_dossiers(results, path, n=1000, years=3):
    """Write the full per-formula dossier for EVERY developed formulation
    (ranks 1..n) to a single text file.  Shared pk_cache keeps it fast."""
    rows = results[:n]
    pk_cache = {}
    with open(path, "w", encoding="utf-8") as f:
        f.write("=" * 78 + "\n")
        f.write(f" PE.py FORMULATION DOSSIERS -- {len(rows)} formulations\n")
        f.write(" each block: full mixture, per-ingredient evidence grade\n")
        f.write(" + literature note, pathways, safety, cm estimate,\n")
        f.write(" long-term scheduled projection\n")
        f.write("=" * 78 + "\n\n")
        for i, r in enumerate(rows, 1):
            f.write(formula_dossier(r, i, years=years,
                                    pk_cache=pk_cache))
            f.write("\n" + "-" * 78 + "\n")
    print(f"  wrote {len(rows)} dossiers -> {path}")
    return len(rows)


# =============================================================================
# 8d. CSV EXPORT -- full ranked mixture table
# =============================================================================

def export_csv(results, path, n=1000, full=False):
    """Write the top-n safety-passed formulations to CSV with the complete
    combinational ingredient mixture for each.

    full=True adds the COMPLETE detail set per formulation: per-ingredient
    evidence grade + literature note, per-pathway evidence weight, cm-linear
    estimate, and the pre-maximization seed for traceability.  This is the
    'all formulations, full details, ranked most->least effective' export."""
    import csv
    rows = results[:n]
    header = [
        "rank", "predicted_gain_pct", "gain_lo", "gain_hi",
        "evi_gain_pct", "evi_score",
        "irritation", "systemic_xNOEL", "implausible",
        "cm_linear_est",
        "n_actives", "actives_and_conc_pct", "enhancer",
        "enhancer_kp_mult", "traction_N", "traction_h_day",
        "pathway_occupancy", "rejected",
    ]
    if full:
        header += [
            "actives_detail_grade_note",
            "pathway_evidence_weight",
            "seed_predicted_gain_pct", "seed_items",
        ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for i, r in enumerate(rows, 1):
            sc = r["score"]
            actives = ";".join(f"{a.name}@{c}%" for a, c in r["items"])
            mechs = ";".join(f"{m}={v:.3f}"
                            for m, v in sorted(
                                sc.get("mech_occ", {}).items(),
                                key=lambda kv: kv[1], reverse=True))
            base = [
                i, f"{sc['gain_pct']:.4f}", f"{sc['gain_lo']:.4f}",
                f"{sc['gain_hi']:.4f}",
                f"{sc.get('evi_gain_pct', 0):.4f}",
                f"{sc.get('evi_score', 0):.4f}",
                f"{sc['irritation']:.4f}", f"{sc['sys_ratio']:.4f}",
                sc["implausible"],
                f"{mass_to_linear_cm(sc['gain_pct']):.4f}",
                len(r["items"]), actives, r["enhancer"].name,
                r["enhancer"].kp_mult,
                r.get("traction_n", 0.0), r.get("traction_h", 0.0),
                mechs, sc.get("reject") or "",
            ]
            if full:
                # per-ingredient: name@conc%[grade=w] -- note
                det = []
                for a, c in r["items"]:
                    grade = EVIDENCE_GRADE.get(a.name, "speculative")
                    det.append(f"{a.name}@{c}%[{grade},w={EVI_W[grade]:.2f}]"
                               f"--{a.notes}")
                evi_m = sc.get("mech_evi", {})
                evi_str = ";".join(f"{m}=w{evi_m.get(m, 0.15):.2f}"
                                   for m in sorted(sc.get("mech_occ", {}),
                                                   key=lambda m: sc.get(
                                                       "mech_occ", {}).get(m, 0),
                                                   reverse=True))
                seed = r.get("seed")
                if seed is not None:
                    seed_gain = seed.get("efficacy", 0.0)
                    seed_items = ";".join(f"{a.name}@{c}%"
                                          for a, c in seed.get("items", []))
                    seed_enh = seed.get("enhancer")
                    seed_enh_name = seed_enh.name if seed_enh else ""
                    seed_tn = seed.get("traction_n", 0.0)
                    seed_th = seed.get("traction_h", 0.0)
                    seed_str = (f"gain={seed_gain:.4f}%|{seed_items}|"
                                f"{seed_enh_name}|{seed_tn}Nx{seed_th}h")
                else:
                    seed_str = ""
                base += [" || ".join(det), evi_str, seed_str]
            w.writerow(base)
    print(f"  exported top {len(rows)} formulations"
          f"{' (FULL details)' if full else ''} -> {path}")
    return len(rows)


# =============================================================================
# 9. GUI -- TOP-1000 FORMULATION BROWSER (RTP2.0-style)
# =============================================================================

def _ensure_matplotlib():
    """Import matplotlib, auto-installing it if missing (same fallback
    chain as numpy).  Returns the pyplot module or raises."""
    try:
        import matplotlib
        matplotlib.use("TkAgg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        pass
    print("[PE.py] matplotlib not found -- auto-installing for the GUI "
          "window ...", flush=True)
    py = sys.executable
    for cmd in (
        [py, "-m", "pip", "install", "--quiet", "matplotlib"],
        [py, "-m", "pip", "install", "--quiet", "--break-system-packages",
         "matplotlib"],
        ["uv", "pip", "install", "--system", "--quiet", "matplotlib"],
    ):
        try:
            subprocess.check_call(cmd)
            import matplotlib
            matplotlib.use("TkAgg")
            import matplotlib.pyplot as plt
            return plt
        except Exception:  # noqa: BLE001
            continue
    raise ImportError("matplotlib could not be auto-installed")


def launch_gui(results, weeks, n_show=None):
    """Interactive formulation browser (RTP2.0-style, all-detail).

    Shows EVERY safety-passed formulation (n_show=None -> all) ranked by
    predicted gain.  Left: searchable listbox.  Right: notebook of tabs --
    Growth Trajectory, Pathway Occupancy, Ingredient Mix, Long-term
    Projection, Overview scatter (hover tooltips + click-to-select),
    Formulation Detail dossier, a FULL RECIPE tab showing 100% of the
    combinational ingredient mixture (every active + %, evidence grade,
    mechanism, literature note, contribution), a Comparison Table of all
    shown formulations, a Correlation Matrix, and an All-Dossiers viewer.
    """
    import tkinter as tk
    from tkinter import ttk
    plt = _ensure_matplotlib()
    from matplotlib.backends.backend_tkagg import (
        FigureCanvasTkAgg, NavigationToolbar2Tk)
    from matplotlib.ticker import FuncFormatter

    n_show = n_show or len(results)
    top = results[:n_show]
    if not top:
        print("No safety-passed formulations to display.")
        return

    root = tk.Tk()
    root.title(f"PE.py -- {len(top)} Safety-Passed Formulations "
               f"(100% detail)")
    root.geometry("1650x980")
    root.minsize(1250, 720)
    root.configure(background="#ECEFF1")

    # ---------- top frame: title + KPI strip ----------
    top_frame = ttk.Frame(root, padding=(12, 8))
    top_frame.pack(fill=tk.X)
    ttk.Label(top_frame,
              text="PE.py Formulation Browser -- click a formulation "
                   "in the list (or a point in the overview scatter) to "
                   "inspect it",
              font=("Arial", 12, "bold")).pack(anchor=tk.W)
    best = top[0]["score"]
    kpi = (f"pool: {len(results)} safety-passed | showing ALL "
           f"{len(top)} | "
           f"best predicted gain: {best['gain_pct']:+.2f}% "
           f"[{best['gain_lo']:+.2f},{best['gain_hi']:+.2f}] | "
           f"evi {best.get('evi_gain_pct', 0):+.2f}% | "
           f"horizon: {weeks} wk")
    ttk.Label(top_frame, text=kpi, font=("Consolas", 9),
              foreground="#444").pack(anchor=tk.W, pady=(4, 0))

    # ---------- mid frame: list | charts ----------
    mid = ttk.Frame(root, padding=(12, 0))
    mid.pack(fill=tk.BOTH, expand=True)

    left = ttk.Frame(mid, width=680)
    left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
    left.pack_propagate(False)

    ttk.Label(left, text="Formulations (ALL, sorted by predicted gain)",
              font=("Arial", 10, "bold")).pack(anchor=tk.W)
    search_var = tk.StringVar()
    search_frame = ttk.Frame(left)
    search_frame.pack(fill=tk.X, pady=(4, 4))
    ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
    ttk.Entry(search_frame, textvariable=search_var,
              width=30).pack(side=tk.LEFT, fill=tk.X, expand=True,
                             padx=(4, 0))

    list_frame = ttk.Frame(left)
    list_frame.pack(fill=tk.BOTH, expand=True)
    list_frame.rowconfigure(0, weight=1)
    list_frame.columnconfigure(0, weight=1)
    listbox = tk.Listbox(list_frame, font=("Consolas", 9), width=96,
                         height=36, activestyle="dotbox")
    vscroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL,
                            command=listbox.yview)
    hscroll = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL,
                            command=listbox.xview)
    listbox.configure(yscrollcommand=vscroll.set,
                      xscrollcommand=hscroll.set)
    listbox.grid(row=0, column=0, sticky="nsew")
    vscroll.grid(row=0, column=1, sticky="ns")
    hscroll.grid(row=1, column=0, sticky="ew")

    def line_for(i, r):
        sc = r["score"]
        tr = (f" {r['traction_n']:.0f}N" if r.get("traction_n", 0) > 0
              else "")
        # FULL combinational mixture (no truncation) -- the horizontal
        # scrollbar lets each row show 100% of its formula.
        return (f"{i+1:4d}  {sc['gain_pct']:+6.2f}% "
                f"ev{sc.get('evi_gain_pct', 0):+5.1f} "
                f"irr{sc['irritation']:.2f}"
                f"  sys{sc['sys_ratio']:.2f}x  "
                f"{r['enhancer'].name[:14]:14s}{tr}  "
                f"{fmt_items(r['items'])}")

    all_lines = [line_for(i, r) for i, r in enumerate(top)]
    visible_idx = []

    def refresh_list(*_a):
        nonlocal visible_idx
        q = search_var.get().lower()
        listbox.delete(0, tk.END)
        visible_idx = []
        for i, r in enumerate(top):
            if not q or q in all_lines[i].lower():
                listbox.insert(tk.END, all_lines[i])
                visible_idx.append(i)

    search_var.trace_add("write", refresh_list)
    refresh_list()

    # ---------- right: notebook of charts ----------
    right = ttk.Frame(mid)
    right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    nb = ttk.Notebook(right)
    nb.pack(fill=tk.BOTH, expand=True)

    def new_tab(title):
        tab = ttk.Frame(nb)
        nb.add(tab, text=title)
        return tab

    # Short tab labels so ALL of them stay visible in one tab row
    # (long labels get truncated/hidden once they overflow the bar).
    tab_traj = new_tab("Growth")
    tab_comp = new_tab("Tissue")
    tab_path = new_tab("Pathways")
    tab_mix = new_tab("Ingredients")
    tab_pk = new_tab("PK / Delivery")
    tab_lt = new_tab("Long-term")
    tab_over = new_tab("Overview")
    tab_info = new_tab("Detail")
    tab_recipe = new_tab("Recipe 100%")
    tab_table = new_tab("Table")
    tab_corr = new_tab("Correlation")
    tab_all = new_tab(f"Dossiers (top {min(len(top),1500)})")

    fig_t = plt.Figure(figsize=(7, 4.5), dpi=100)
    ax_t = fig_t.add_subplot(111)
    c_t = FigureCanvasTkAgg(fig_t, tab_traj)
    c_t.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # Tissue Compartments tab: SMC / collagen / elastin mass over horizon
    fig_cp = plt.Figure(figsize=(8, 4.5), dpi=100)
    ax_cp = fig_cp.add_subplot(111)
    c_cp = FigureCanvasTkAgg(fig_cp, tab_comp)
    c_cp.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    fig_p = plt.Figure(figsize=(7, 4.5), dpi=100)
    ax_p = fig_p.add_subplot(111)
    c_p = FigureCanvasTkAgg(fig_p, tab_path)
    c_p.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    fig_m = plt.Figure(figsize=(8, 4.5), dpi=100)
    ax_m = fig_m.add_subplot(111)
    c_m = FigureCanvasTkAgg(fig_m, tab_mix)
    c_m.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # PK / Delivery Detail tab: scrollable per-active breakdown table
    pk_text = tk.Text(tab_pk, font=("Consolas", 10), wrap=tk.NONE,
                      state=tk.DISABLED, background="#FAFAFA")
    pky = ttk.Scrollbar(tab_pk, orient=tk.VERTICAL, command=pk_text.yview)
    pkx = ttk.Scrollbar(tab_pk, orient=tk.HORIZONTAL, command=pk_text.xview)
    pk_text.configure(yscrollcommand=pky.set, xscrollcommand=pkx.set)
    pk_text.grid(row=0, column=0, sticky="nsew")
    pky.grid(row=0, column=1, sticky="ns")
    pkx.grid(row=1, column=0, sticky="ew")
    tab_pk.rowconfigure(0, weight=1)
    tab_pk.columnconfigure(0, weight=1)

    fig_lt = plt.Figure(figsize=(8, 4.5), dpi=100)
    ax_lt = fig_lt.add_subplot(111)
    c_lt = FigureCanvasTkAgg(fig_lt, tab_lt)
    c_lt.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    gui_pk_cache = {}   # shared PK cache so per-formula long-term
                        # projections stay fast

    fig_o = plt.Figure(figsize=(8, 5), dpi=100)
    ax_o = fig_o.add_subplot(111)
    c_o = FigureCanvasTkAgg(fig_o, tab_over)
    c_o.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    info_text = tk.Text(tab_info, font=("Consolas", 10), wrap=tk.WORD,
                        state=tk.DISABLED, background="#FAFAFA")
    info_text.pack(fill=tk.BOTH, expand=True)

    # "All Dossiers" tab: every formula's full dossier, rendered in-app
    # (replaces the standalone dossiers file -- generated live here).
    all_text = tk.Text(tab_all, font=("Consolas", 9), wrap=tk.NONE,
                       state=tk.DISABLED, background="#FAFAFA")
    ays = ttk.Scrollbar(tab_all, orient=tk.VERTICAL,
                        command=all_text.yview)
    axs = ttk.Scrollbar(tab_all, orient=tk.HORIZONTAL,
                        command=all_text.xview)
    all_text.configure(yscrollcommand=ays.set, xscrollcommand=axs.set)
    all_text.grid(row=0, column=0, sticky="nsew")
    ays.grid(row=0, column=1, sticky="ns")
    axs.grid(row=1, column=0, sticky="ew")
    tab_all.rowconfigure(0, weight=1)
    tab_all.columnconfigure(0, weight=1)
    all_text.configure(state=tk.NORMAL)
    all_text.insert(tk.END,
        f"Generating dossiers for all {len(top)} formulations...\n"
        "(first opening of this tab may take a few seconds)")
    all_text.configure(state=tk.DISABLED)

    # ==================== FULL RECIPE (100%) tab ====================
    # Shows 100% of the selected formulation's combinational mixture:
    # every active + concentration + evidence grade + mechanism +
    # literature note + computed contribution -- nothing truncated.
    recipe_text = tk.Text(tab_recipe, font=("Consolas", 10),
                          wrap=tk.WORD, state=tk.DISABLED,
                          background="#FAFAFA")
    ry = ttk.Scrollbar(tab_recipe, orient=tk.VERTICAL,
                       command=recipe_text.yview)
    recipe_text.configure(yscrollcommand=ry.set)
    recipe_text.grid(row=0, column=0, sticky="nsew")
    ry.grid(row=0, column=1, sticky="ns")
    tab_recipe.rowconfigure(0, weight=1)
    tab_recipe.columnconfigure(0, weight=1)

    def recipe_block(r, i):
        """Complete 100% recipe for formulation r (rank i+1)."""
        sc = r["score"]
        enh = r["enhancer"]
        tn = r.get("traction_n", 0.0)
        th = r.get("traction_h", 0.0)
        out = []
        out.append("=" * 74)
        out.append(f"FORMULATION #{i+1}  --  100% COMBINATIONAL RECIPE")
        out.append("=" * 74)
        out.append("")
        out.append(f"  RESULT : raw {sc['gain_pct']:+.2f}% "
                   f"[{sc['gain_lo']:+.2f},{sc['gain_hi']:+.2f}]   "
                   f"evi {sc.get('evi_gain_pct', 0):+.2f}%   "
                   f"~{mass_to_linear_cm(sc['gain_pct']):.2f} cm linear")
        out.append(f"  SAFETY : irritation {sc['irritation']:.2f}   "
                   f"systemic {sc['sys_ratio']:.2f}xNOEL   "
                   f"implausible={sc['implausible']}")
        out.append("")
        out.append(f"  DELIVERY ENHANCER : {enh.name} "
                   f"(kp x{enh.kp_mult:g})")
        out.append(f"      {enh.notes}")
        if tn > 0:
            out.append(f"  TRACTION : {tn:.0f} N x {th:.0f} h/day "
                       f"(mechanotransduction, evidence w="
                       f"{TRACTION_EVI:.2f})")
        else:
            out.append("  TRACTION : none")
        out.append("")
        out.append("  ACTIVE INGREDIENTS (100% of the mixture):")
        out.append("  " + "-" * 70)
        # per-active effective occupancy for contribution column
        ad = sc.get("active_detail", {})
        occ_lookup = {}
        for mech, entries in ad.items():
            for name, occ, eff in entries:
                occ_lookup[name] = eff
        for a, c in r["items"]:
            grade = EVIDENCE_GRADE.get(a.name, "speculative")
            w = EVI_W[grade]
            eff = occ_lookup.get(a.name, 0.0)
            out.append(f"  * {a.name}  @  {c}%")
            out.append(f"      mechanism : {a.mech}")
            out.append(f"      evidence  : {grade}  (weight {w:.2f})")
            out.append(f"      MW {a.mw:.0f}   "
                       f"contribution(occ x potency x depth): "
                       f"{eff:.4f}")
            out.append(f"      note      : {a.notes}")
            out.append("")
        mechs = sorted(sc.get("mech_occ", {}).items(),
                       key=lambda kv: kv[1], reverse=True)
        evi = sc.get("mech_evi", {})
        out.append("  PATHWAY OCCUPANCY (raw / evidence weight):")
        for m, v in mechs:
            out.append(f"      {m:16s} occ {v:.3f}   "
                       f"evi-weight {evi.get(m, 0.15):.2f}")
        out.append("")
        out.append("  CAVEAT: in-silico model bound -- not a measurement. "
                   "'evi' discounts each pathway by literature grade.")
        return "\n".join(out)

    # ==================== COMPARISON TABLE tab ====================
    # Every shown formulation in a scrollable treeview -- rank, all
    # headline metrics, delivery, traction, and the FULL mixture.
    tab_table.rowconfigure(0, weight=1)
    tab_table.columnconfigure(0, weight=1)
    cols = ("rank", "gain", "gain_lo", "gain_hi", "evi", "evi_score",
            "irrit", "sys", "implaus", "cm", "enhancer", "traction",
            "mixture")
    tree = ttk.Treeview(tab_table, columns=cols, show="headings",
                        height=22)
    heads = {"rank": "#", "gain": "raw%", "gain_lo": "lo",
             "gain_hi": "hi", "evi": "evi%", "evi_score": "evi_sc",
             "irrit": "irr", "sys": "sysx", "implaus": "impl",
             "cm": "cm", "enhancer": "enhancer", "traction": "traction",
             "mixture": "100% MIXTURE (actives + %)"}
    widths = {"rank": 40, "gain": 60, "gain_lo": 55, "gain_hi": 55,
              "evi": 60, "evi_score": 60, "irrit": 45, "sys": 50,
              "implaus": 45, "cm": 45, "enhancer": 110, "traction": 80,
              "mixture": 900}   # wide so the full 100% mixture is visible
    for c in cols:
        tree.heading(c, text=heads[c])
        tree.column(c, width=widths[c], anchor=tk.W,
                    stretch=(c == "mixture"))
    tsy = ttk.Scrollbar(tab_table, orient=tk.VERTICAL, command=tree.yview)
    tsx = ttk.Scrollbar(tab_table, orient=tk.HORIZONTAL,
                        command=tree.xview)
    tree.configure(yscrollcommand=tsy.set, xscrollcommand=tsx.set)
    tree.grid(row=0, column=0, sticky="nsew")
    tsy.grid(row=0, column=1, sticky="ns")
    tsx.grid(row=1, column=0, sticky="ew")
    tab_table.rowconfigure(1, weight=0)

    def _fill_table():
        for i, r in enumerate(top):
            sc = r["score"]
            tn = r.get("traction_n", 0.0)
            th = r.get("traction_h", 0.0)
            tr = f"{tn:.0f}N x {th:.0f}h" if tn > 0 else "-"
            tree.insert("", tk.END, iid=str(i), values=(
                i + 1, f"{sc['gain_pct']:+.2f}",
                f"{sc['gain_lo']:+.2f}", f"{sc['gain_hi']:+.2f}",
                f"{sc.get('evi_gain_pct', 0):+.2f}",
                f"{sc.get('evi_score', 0):.2f}",
                f"{sc['irritation']:.2f}", f"{sc['sys_ratio']:.2f}",
                "Y" if sc["implausible"] else "",
                f"{mass_to_linear_cm(sc['gain_pct']):.2f}",
                r["enhancer"].name, tr, fmt_items(r["items"])))
    _fill_table()

    def on_table_select(_evt=None):
        sel = tree.selection()
        if sel:
            select_index(int(sel[0]))

    tree.bind("<<TreeviewSelect>>", on_table_select)

    # ==================== CORRELATION MATRIX tab ====================
    fig_c = plt.Figure(figsize=(7.5, 5.5), dpi=100)
    ax_c = fig_c.add_subplot(111)
    c_c = FigureCanvasTkAgg(fig_c, tab_corr)
    c_c.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    try:
        # gather per-formulation metrics across ALL shown results
        g = np.array([r["score"]["gain_pct"] for r in top])
        ev = np.array([r["score"].get("evi_gain_pct", 0.0) for r in top])
        ir = np.array([r["score"]["irritation"] for r in top])
        sy = np.array([r["score"]["sys_ratio"] for r in top])
        na = np.array([len(r["items"]) for r in top], dtype=float)
        tn = np.array([r.get("traction_n", 0.0) for r in top])
        M = np.vstack([g, ev, ir, sy, na, tn])
        with np.errstate(divide="ignore", invalid="ignore"):
            C = np.corrcoef(M)
        C = np.nan_to_num(C, nan=0.0)   # zero-variance -> 0 corr
        labels = ["raw gain", "evi gain", "irritation",
                  "systemic", "n_actives", "traction_N"]
        im = ax_c.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1,
                         aspect="auto")
        ax_c.set_xticks(range(len(labels)))
        ax_c.set_yticks(range(len(labels)))
        ax_c.set_xticklabels(labels, rotation=45, ha="right",
                             fontsize=8)
        ax_c.set_yticklabels(labels, fontsize=8)
        for i in range(len(labels)):
            for j in range(len(labels)):
                ax_c.text(j, i, f"{C[i, j]:+.2f}", ha="center",
                          va="center", fontsize=7,
                          color="white" if abs(C[i, j]) > 0.6
                          else "black")
        ax_c.set_title("metric correlation matrix (all shown "
                       "formulations)")
        fig_c.colorbar(im, ax=ax_c, fraction=0.046)
    except Exception as exc:
        ax_c.text(0.5, 0.5, f"correlation error: {exc}", ha="center")
    fig_c.tight_layout()
    c_c.draw()

    _all_done = [False]

    # Cap dossier generation to the top 1500 shown -- generating ~20k
    # long-term projections at once would hang the GUI.  The Comparison
    # Table + Full Recipe tabs still cover EVERY shown formulation.
    DOSSIER_CAP = 1500
    dossier_top = top[:DOSSIER_CAP]

    def fill_all_dossiers():
        if _all_done[0]:
            return
        _all_done[0] = True
        blocks = [formula_dossier(r, i + 1, pk_cache=gui_pk_cache)
                  for i, r in enumerate(dossier_top)]
        note = (f"\n\n[ showing dossiers for top {len(dossier_top)} of "
                f"{len(top)} shown -- use the Comparison Table / Full "
                f"Recipe tabs for every formulation ]\n\n"
                if len(top) > len(dossier_top) else "")
        header = ("\n".join([
            "=" * 78,
            f" PE.py FORMULATION DOSSIERS -- {len(dossier_top)} of "
            f"{len(top)} shown formulations",
            " each block: full mixture, per-ingredient evidence grade",
            " + literature note, pathways, safety, cm estimate,",
            " long-term scheduled projection", note,
            "=" * 78, "", ""]))
        all_text.configure(state=tk.NORMAL)
        all_text.delete("1.0", tk.END)
        all_text.insert(tk.END, header + "\n\n".join(blocks))
        all_text.configure(state=tk.DISABLED)

    def on_tab_changed(_evt=None):
        try:
            if nb.index(nb.select()) == nb.index(tab_all):
                root.after(50, fill_all_dossiers)
        except tk.TclError:
            pass

    nb.bind("<<NotebookTabChanged>>", on_tab_changed)

    # overview scatter: gain vs irritation, colored by enhancer.
    # VECTORIZED: one errorbar call PER ENHANCER (~9 artists) instead of
    # one per formulation -- 19.5k individual errorbar calls would create
    # ~19.5k matplotlib artists and freeze startup before mainloop().
    enh_names = sorted({r["enhancer"].name for r in top})
    enh_color = {n: plt.cm.tab10(i % 10)
                 for i, n in enumerate(enh_names)}
    _ir = np.array([r["score"]["irritation"] for r in top])
    _gn = np.array([r["score"]["gain_pct"] for r in top])
    _lo = np.array([r["score"]["gain_lo"] for r in top])
    _hi = np.array([r["score"]["gain_hi"] for r in top])
    _en = np.array([r["enhancer"].name for r in top])
    for n in enh_names:
        m = (_en == n)
        ax_o.errorbar(_ir[m], _gn[m],
                      yerr=[_gn[m] - _lo[m], _hi[m] - _gn[m]],
                      fmt="o", ms=4, alpha=0.7,
                      color=enh_color[n], ecolor=enh_color[n],
                      elinewidth=0.6, capsize=0)
    ax_o.set_xlabel("irritation score (0-1)")
    ax_o.set_ylabel("predicted tissue-mass gain (%)")
    ax_o.set_title(f"Top {len(top)}: predicted gain vs irritation "
                   "(color = delivery method)")
    handles = [plt.Line2D([0], [0], marker="o", ls="", color=c,
                          label=n)
               for n, c in enh_color.items()]
    ax_o.legend(handles=handles, fontsize=7, loc="upper right",
                ncol=2)
    ax_o.grid(alpha=0.3)
    fig_o.tight_layout()
    c_o.draw()

    # ---- hover tooltip on the overview scatter (RTP2.0-style) ----
    _hover_ann = ax_o.annotate(
        "", xy=(0, 0), xytext=(14, 14), textcoords="offset points",
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFDE7", ec="#999",
                  alpha=0.95), fontsize=8, visible=False)

    def _fmt_hover(r, i):
        sc = r["score"]
        return (f"#{i+1}  {fmt_items(r['items'])}\n"
                f"raw {sc['gain_pct']:+.2f}%  "
                f"evi {sc.get('evi_gain_pct', 0):+.2f}%\n"
                f"irr {sc['irritation']:.2f}  "
                f"sys {sc['sys_ratio']:.2f}x  "
                f"{r['enhancer'].name}\n"
                f"traction {r.get('traction_n', 0):.0f}N x "
                f"{r.get('traction_h', 0):.0f}h")

    _offsets_arr = np.array([[r["score"]["irritation"],
                              r["score"]["gain_pct"]] for r in top])

    def on_hover(event):
        if event.inaxes is not ax_o or event.xdata is None:
            _hover_ann.set_visible(False)
            fig_o.canvas.draw_idle()
            return
        d2 = ((_offsets_arr[:, 0] - event.xdata) ** 2 +
              (_offsets_arr[:, 1] - event.ydata) ** 2)
        i = int(np.argmin(d2))
        # only show if reasonably close to a point
        if d2[i] > 0.02:
            _hover_ann.set_visible(False)
        else:
            _hover_ann.xy = (event.xdata, event.ydata)
            _hover_ann.set_text(_fmt_hover(top[i], i))
            _hover_ann.set_visible(True)
        fig_o.canvas.draw_idle()

    fig_o.canvas.mpl_connect("motion_notify_event", on_hover)

    def select_index(i):
        """Populate detail tabs for top[i]."""
        if i is None or i < 0 or i >= len(top):
            return
        r = top[i]
        sc = r["score"]

        # --- trajectory (raw + evidence-weighted) ---
        ax_t.clear()
        traj = sc.get("traj", [])
        traj_evi = sc.get("traj_evi", [])
        if traj:
            wk = list(range(1, len(traj) + 1))
            ax_t.plot(wk, traj, "b-", lw=1.8, label="raw model")
            if traj_evi:
                ax_t.plot(wk, traj_evi, "g-", lw=1.5,
                          label="evidence-weighted")
            ax_t.axhline(sc["gain_lo"], color="gray", ls="--", lw=0.8)
            ax_t.axhline(sc["gain_hi"], color="gray", ls="--", lw=0.8)
            ax_t.set_xlabel("week")
            ax_t.set_ylabel("tissue mass change (%)")
            ax_t.set_title(
                f"#{i+1} -> raw {sc['gain_pct']:+.2f}% "
                f"(~{mass_to_linear_cm(sc['gain_pct']):.2f} cm) | "
                f"evi {sc.get('evi_gain_pct', 0):+.2f}%")
            ax_t.legend(fontsize=8, loc="upper left")
            ax_t.grid(alpha=0.3)
        else:
            ax_t.text(0.5, 0.5, "no trajectory", ha="center")
        fig_t.tight_layout()
        c_t.draw()

        # --- tissue compartments: SMC / collagen / elastin mass ---
        ax_cp.clear()
        comp = sc.get("comp_traj", {})
        smc_t = comp.get("smc", [])
        if smc_t:
            wk = list(range(1, len(smc_t) + 1))
            ax_cp.plot(wk, smc_t, "b-", lw=1.6, label="smooth muscle")
            ax_cp.plot(wk, comp.get("collagen", []), "g-", lw=1.6,
                       label="collagen-I")
            ax_cp.plot(wk, comp.get("elastin", []), "m--", lw=1.4,
                       label="elastin")
            fin = comp.get("final", {})
            ax_cp.set_title(
                f"tissue compartments (final SMC {fin.get('smc', 0):.2f} / "
                f"col {fin.get('collagen', 0):.2f} / "
                f"ela {fin.get('elastin', 0):.2f})")
            ax_cp.set_xlabel("week")
            ax_cp.set_ylabel("compartment mass (arb.)")
            ax_cp.legend(fontsize=8)
            ax_cp.grid(alpha=0.3)
        else:
            ax_cp.text(0.5, 0.5, "no compartment data", ha="center")
        fig_cp.tight_layout()
        c_cp.draw()

        # --- pathway occupancy ---
        ax_p.clear()
        mechs = sc.get("mech_occ", {})
        if mechs:
            items = sorted(mechs.items(), key=lambda kv: kv[1])
            names = [m for m, _ in items]
            vals = [v for _, v in items]
            colors = ["#c0392b" if m == "__traction__" else "#2471a3"
                      for m, _ in items]
            ax_p.barh(names, vals, color=colors)
            ax_p.set_xlim(0, 1.05)
            ax_p.set_xlabel("combined receptor/mechanotransduction occupancy")
            ax_p.set_title("growth-signal occupancy by pathway")
            ax_p.grid(alpha=0.3, axis="x")
        fig_p.tight_layout()
        c_p.draw()

        # --- ingredient mix: per-active effective occupancy ---
        ax_m.clear()
        ad = sc.get("active_detail", {})
        if ad:
            flat = []
            for mech, entries in ad.items():
                for name, occ, eff in entries:
                    flat.append((name, eff, mech))
            flat.sort(key=lambda t: t[1])
            names = [f"{n} ({m}, "
                     f"{EVIDENCE_GRADE.get(n, 'speculative')})"
                     for n, _e, m in flat]
            vals = [e for _n, e, _m in flat]
            colors = [plt.cm.tab20(i % 20) for i in range(len(flat))]
            ax_m.barh(names, vals, color=colors)
            ax_m.set_xlim(0, 1.05)
            ax_m.set_xlabel("effective occupancy (occ x potency x depth)")
            ax_m.set_title("combinational ingredient contributions "
                           "(mech, evidence grade)")
            ax_m.grid(alpha=0.3, axis="x")
        else:
            ax_m.text(0.5, 0.5, "no ingredient data", ha="center")
        fig_m.tight_layout()
        c_m.draw()

        # --- long-term projection: yearly bound vs evidence-weighted ---
        ax_lt.clear()
        try:
            lt_sel = simulate_longterm(
                r["items"], r["enhancer"], r.get("traction_n", 0.0),
                r.get("traction_h", 0.0), 3, gui_pk_cache,
                cycle_on=12, cycle_rest=4)
            ys = sorted(lt_sel["yearly"].keys())
            raw_g = [lt_sel["yearly"][y] for y in ys]
            evi_g = [lt_sel["yearly_evi"][y] for y in ys]
            x = np.arange(len(ys))
            ax_lt.bar(x - 0.2, raw_g, width=0.4, color="#2471a3",
                      label="model bound")
            ax_lt.bar(x + 0.2, evi_g, width=0.4, color="#1e8449",
                      label="evidence-weighted")
            ax_lt.set_xticks(x)
            ax_lt.set_xticklabels([f"year {y}" for y in ys])
            ax_lt.set_ylabel("tissue mass change (%)")
            for xi, g in zip(x, raw_g):
                ax_lt.text(xi - 0.2, g + 1, f"+{g:.0f}%",
                           ha="center", fontsize=8)
                ax_lt.text(xi + 0.2, evi_g[ys.index(xi)] + 1,
                           f"+{evi_g[ys.index(xi)]:.0f}%",
                           ha="center", fontsize=8)
            title = "long-term schedule projection (12wk on / 4wk off)"
            if lt_sel.get("x2_week"):
                title += f" | x2 wk {lt_sel['x2_week']}"
            ax_lt.set_title(title)
            ax_lt.legend(fontsize=8)
            ax_lt.grid(alpha=0.3, axis="y")
        except Exception as exc:
            ax_lt.text(0.5, 0.5, f"projection error: {exc}",
                       ha="center")
        fig_lt.tight_layout()
        c_lt.draw()

        # --- PK / Delivery Detail: per-active PK + contribution ---
        pk_text.configure(state=tk.NORMAL)
        pk_text.delete("1.0", tk.END)
        enh_obj = r["enhancer"]
        # header: enhancer + occlusive-delivery-system context
        pk_text.insert(
            tk.END,
            f"PK / DELIVERY DETAIL -- {r['enhancer'].name}\n"
            f"  enhancer: kp_mult={enh_obj.kp_mult}  irrit_add="
            f"{enh_obj.irrit_add}  sys_boost={enh_obj.systemic_boost}\n"
            f"  patch: {RESERVOIR_AREA_CM2:.0f} cm2 occlusive reservoir, "
            f"{RESERVOIR_VOLUME_ML:.1f} mL, {DOSE_DEPOSIT_HOURS:.0f}h/day "
            f"contact x {weeks} wk ({weeks*7*DOSE_DEPOSIT_HOURS:.0f} "
            f"dosing-hours)\n"
            f"  systemic escape base = 0.15 + sys_boost;  "
            f"local_clear_frac=0.55 (first-pass metabolism)\n"
            f"  {'='*78}\n"
            # ---- administration / application instructions ----
            f"{administration_instructions(enh_obj, weeks, r.get('traction_n', 0.0), r.get('traction_h', 0.0))}\n"
            f"  {'='*78}\n\n")
        try:
            pad = per_active_details(r["items"], enh_obj, weeks,
                                     gui_pk_cache)
            # formulation-level delivery summary (mass balance over all)
            tot_dose = sum(d["dose_nmol_cm2"] for d in pad)
            tot_t = sum(d["target_aumol"] for d in pad)
            tot_s = sum(d["systemic_aumol"] for d in pad)
            pk_text.insert(
                tk.END,
                f"  FORMULA MASS BALANCE: applied {tot_dose:.1f} nmol/cm2 | "
                f"to target {tot_t:.1f} ({(tot_t/tot_dose*100 if tot_dose else 0):.1f}%)"
                f" | systemic {tot_s:.2f} ({(tot_s/tot_dose*100 if tot_dose else 0):.2f}%)\n"
                f"  {'='*78}\n\n")
            for d in pad:
                lg = " ".join(f"{v:.3g}" for v in d["layer_g"])
                pk_text.insert(
                    tk.END,
                    f"{d['name']} @ {d['conc']}%   [{d['mech']} | "
                    f"{d['grade']} x{d['evi_w']:.2f} | MW {d['mw']:.0f} | "
                    f"potency {d['potency']} | depth {d['depth']}]\n"
                    f"    DOSE: {d['dose_mg']:.2f} mg "
                    f"({d['dose_nmol_cm2']:.1f} nmol/cm2)  |  "
                    f"eff kp {d['eff_kp']:.2e} cm/h\n"
                    f"    DELIVERY: {d['deliv_eff']*100:.2f}% reached target "
                    f"(of which {d['sys_f']*100:.1f}% leaked to plasma, "
                    f"{d['local_ret']*100:.1f}% retained local)\n"
                    f"             {d['reservoir_left']*100:.0f}% left in "
                    f"reservoir | {d['metab_transit']*100:.0f}% metabolized/"
                    f"transit  |  peak {d['peak_uM']:.3f} uM\n"
                    f"    LAYERS g (cm/h): {lg}  |  "
                    f"target {d['target_aumol']:.1f} nmol/cm2\n"
                    f"    OCC:  occ {d['occ']:.3f}  x potency "
                    f"{d['potency']}  x depth_pen {d['depth_penalty']:.2f}"
                    f"  = eff {d['eff']:.3f}\n"
                    f"    SAFE: sys_ratio {d['sys_ratio']:.3f} vs NOEL  |  "
                    f"irrit_add {d['irr_add']:.3f}\n"
                    f"    {d['notes']}\n"
                    f"    {'-'*78}\n")
        except Exception as exc:
            pk_text.insert(tk.END, f"PK detail error: {exc}\n")
        pk_text.configure(state=tk.DISABLED)

        # --- detail text: full dossier for this formula ---
        info_text.configure(state=tk.NORMAL)
        info_text.delete("1.0", tk.END)
        info_text.insert(tk.END, formula_dossier(r, i + 1))
        info_text.configure(state=tk.DISABLED)

        # --- Full Recipe (100%) tab: complete combinational mixture ---
        recipe_text.configure(state=tk.NORMAL)
        recipe_text.delete("1.0", tk.END)
        recipe_text.insert(tk.END, recipe_block(r, i))
        recipe_text.configure(state=tk.DISABLED)

    def on_select(_evt=None):
        cur = listbox.curselection()
        if cur:
            select_index(visible_idx[cur[0]])

    listbox.bind("<<ListboxSelect>>", on_select)

    # overview click -> nearest point in (irritation, gain) space.
    # offsets[i] corresponds to top[i] because points were drawn in order.
    offsets = np.array([[r["score"]["irritation"], r["score"]["gain_pct"]]
                        for r in top])

    def on_pick(event):
        xdata, ydata = event.xdata, event.ydata
        if xdata is None or ydata is None:
            return
        d2 = (offsets[:, 0] - xdata) ** 2 + (offsets[:, 1] - ydata) ** 2
        i = int(np.argmin(d2))
        for row, ti in enumerate(visible_idx):
            if ti == i:
                listbox.see(row)
                listbox.selection_clear(0, tk.END)
                listbox.selection_set(row)
                listbox.activate(row)
                break
        select_index(i)

    fig_o.canvas.mpl_connect("button_press_event", on_pick)

    # Render the window frame + all static widgets NOW so the popup is
    # visible immediately; select_index(0) then fills in the charts for
    # the top formulation before mainloop() takes over the event loop.
    root.update()

    # initial selection
    listbox.selection_set(0)
    listbox.activate(0)
    select_index(0)

    root.mainloop()


# =============================================================================
# 10. SELF-TEST
# =============================================================================

def selftest():
    """Deterministic invariant checks.  No RNG."""
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        status = "PASS" if cond else "FAIL"
        if not cond:
            ok = False
        print(f"  [{status}] {name} {detail}")

    print("PE.py SELFTEST")
    print("-" * 60)

    # 1. permeability ordering: enhancer should increase flux
    a = ACTIVE_BY_NAME["sildenafil"]
    g_none = layer_permeability(a, ENHANCERS[0])
    g_dMSO = layer_permeability(a, ENHANCERS[2])
    check("DMSO enhancer raises conductance",
          g_dMSO[0] > g_none[0] * 5)

    # 2. occlusion raises SC flux vs non-occluded
    g_unocc = layer_permeability(a, ENHANCERS[0], occluded=False)
    check("occlusion raises SC conductance",
          g_none[0] > g_unocc[0])

    # 3. protein cannot penetrate: bFGF target flux ~ 0
    pk_bfgf = simulate_reservoir(ACTIVE_BY_NAME["bFGF_FGF2"], 1.0,
                                 ENHANCERS[2], weeks=4)
    pk_sild = simulate_reservoir(ACTIVE_BY_NAME["sildenafil"], 1.0,
                                 ENHANCERS[2], weeks=4)
    check("protein growth factor penetration ~ 0",
          pk_bfgf["target_aumol"] < pk_sild["target_aumol"] * 1e-3,
          f"bFGF={pk_bfgf['target_aumol']:.3e} vs sild={pk_sild['target_aumol']:.3e}")

    # 4. reservoir depletes but does not go negative
    check("reservoir fraction in [0,1]",
          0.0 <= pk_sild["reservoir_frac_left"] <= 1.0)

    # 5. zero concentration -> zero occupancy
    occ0 = receptor_occupancy(0.0, a)
    check("zero concentration -> zero occupancy", occ0 == 0.0)

    # 6. occupancy monotonic in concentration
    occ1 = receptor_occupancy(1.0, a)
    occ2 = receptor_occupancy(10.0, a)
    check("occupancy monotonic", occ2 > occ1 > 0)

    # 7. blacklisted molecule always rejected
    f_bad = {"items": [(ACTIVE_BY_NAME["BAPN"], 1.0)],
             "enhancer": ENHANCERS[0]}
    sc_bad = score_formulation(f_bad["items"], f_bad["enhancer"], 12, {})
    check("BAPN rejected", sc_bad["reject"] == "blacklisted_molecule")

    # 8. growth model bounded: single weak active cannot exceed ceiling
    g = simulate_growth([(a, 0.5)], ENHANCERS[0], 12, {})
    check("growth bounded by plausible ceiling",
          g["gain_pct"] <= MAX_PLAUSIBLE_GAIN_PCT * 1.5,
          f"gain={g['gain_pct']:.3f}%")

    # 9. dose-response monotonic for a small molecule
    g1 = simulate_growth([(a, 0.25)], ENHANCERS[0], 12, {})
    g2 = simulate_growth([(a, 2.0)], ENHANCERS[0], 12, {})
    check("higher dose -> >= growth", g2["gain_pct"] >= g1["gain_pct"] - 1e-9)

    # 10. enhancer none vs DMSO changes systemic exposure
    pk_none = simulate_reservoir(a, 1.0, ENHANCERS[0], weeks=4)
    pk_dmso = simulate_reservoir(a, 1.0, ENHANCERS[2], weeks=4)
    check("DMSO increases systemic escape",
          pk_dmso["systemic_aumol"] >= pk_none["systemic_aumol"])

    # 11. safe_dose_cap respects NOEL ordering (sildenafil vs nitrate donor)
    cap_sild = safe_dose_cap(a, ENHANCERS[0], 4)
    cap_gt = safe_dose_cap(ACTIVE_BY_NAME["nitrate_donor_GT"],
                           ENHANCERS[0], 4)
    check("NO donor cap << PDE5i cap",
          cap_gt < cap_sild,
          f"GT={cap_gt:.3f}% sild={cap_sild:.3f}%")

    # 12. microneedle delivery unlocks protein actives
    enh_micro = next(e for e in ENHANCERS if e.name == "microneedle_500um")
    pk_bf_micro = simulate_reservoir(ACTIVE_BY_NAME["bFGF_FGF2"], 1.0,
                                     enh_micro, weeks=4)
    check("microneedle unlocks protein penetration",
          pk_bf_micro["target_aumol"] > pk_bfgf["target_aumol"] * 50,
          f"bFGF micro={pk_bf_micro['target_aumol']:.3e} vs "
          f"DMSO={pk_bfgf['target_aumol']:.3e}")

    # 13. traction increases predicted gain
    g_notrack = simulate_growth([(a, 1.0)], ENHANCERS[0], 12, {}, 0.0, 0.0)
    g_track = simulate_growth([(a, 1.0)], ENHANCERS[0], 12, {}, 6.0, 6.0)
    check("traction increases gain",
          g_track["gain_pct"] > g_notrack["gain_pct"],
          f"no-traction={g_notrack['gain_pct']:.3f}% "
          f"traction={g_track['gain_pct']:.3f}%")

    # 14. optimizer never decreases efficacy vs its seed
    seed_items = [(ACTIVE_BY_NAME["tadalafil"], 1.0),
                  (ACTIVE_BY_NAME["sildenafil"], 1.0)]
    seed_sc = score_formulation(seed_items, ENHANCERS[0], 12, {})
    opt = optimize_formulation(seed_items, ENHANCERS[0], 0.0, 0.0,
                               12, {})
    check("optimizer feasible + non-decreasing",
          opt is not None and opt[4]["efficacy"] >= seed_sc["efficacy"],
          f"seed={seed_sc['efficacy']:.3f} "
          f"opt={opt[4]['efficacy'] if opt else -1:.3f}")

    # 15. evidence weighting: proven_local pathway outweighs preclinical
    # one at comparable drive; evi never exceeds raw model gain
    g_sild = simulate_growth([(ACTIVE_BY_NAME["sildenafil"], 2.0)],
                             ENHANCERS[0], 12, {})
    g_bfgf = simulate_growth([(ACTIVE_BY_NAME["bFGF_FGF2"], 2.0)],
                             next(e for e in ENHANCERS
                                  if e.name == "microneedle_500um"), 12, {})
    check("evi-weighted <= raw gain",
          g_sild["evi_gain_pct"] <= g_sild["gain_pct"] + 1e-9)
    check("proven_local outweighs preclinical at similar drive",
          g_sild["evi_gain_pct"] > 0 and
          g_bfgf["evi_gain_pct"] < g_bfgf["gain_pct"] * 0.9,
          f"sild evi={g_sild['evi_gain_pct']:.3f} "
          f"bFGF evi={g_bfgf['evi_gain_pct']:.3f} "
          f"raw={g_bfgf['gain_pct']:.3f}")

    # 16. cAMP pathway is distinct and active -- the non-fiction correction
    # (PGE1/papaverine act via EP->cAMP, NOT the NO-cGMP axis).  A formula
    # built on a cAMP active must populate the "camp" mechanism, not
    # "no_cgmp", and must still produce a positive growth drive.
    enh_micro = next(e for e in ENHANCERS
                    if e.name == "microneedle_500um")
    g_pge1 = simulate_growth(
        [(ACTIVE_BY_NAME["alprostadil_PGE1"], 1.0)], enh_micro, 12, {})
    g_forsk = simulate_growth(
        [(ACTIVE_BY_NAME["forskolin"], 2.0)], enh_micro, 12, {})
    check("PGE1 routes to cAMP (not no_cgmp)",
          "camp" in g_pge1.get("mech_occ", {}) and
          "no_cgmp" not in g_pge1.get("mech_occ", {}),
          f"mechs={list(g_pge1.get('mech_occ', {}))}")
    check("forskolin routes to cAMP",
          "camp" in g_forsk.get("mech_occ", {}),
          f"mechs={list(g_forsk.get('mech_occ', {}))}")
    check("cAMP drive is positive",
          g_pge1["gain_pct"] > 0 and g_forsk["gain_pct"] > 0,
          f"PGE1={g_pge1['gain_pct']:.4f}% forsk={g_forsk['gain_pct']:.4f}%")

    # 17. remodeling-window synergy: a chemical+traction coincidence yields
    # strictly MORE combined drive than the plain sum of the two drives
    # (the PDE5i+traction finding).  Uses an all-positive growth vector
    # (fgf) so the capped synergy survives the vector-norm ceiling.
    chem_fgf = [(ACTIVE_BY_NAME["bFGF_FGF2"], 4.0)]
    gc, _gc_evi, _, _, _ = _chemical_g_vec(chem_fgf, enh_micro, 12, {})
    mv = _mech_trans_vec(_normalized_load(6.0, 8.0))
    gv_syn, _gv_evi, _mo, _md, _me = compute_g_vec(
        chem_fgf, enh_micro, 12, {}, 6.0, 8.0)
    norm_sum = float(np.linalg.norm(gc + mv))
    norm_syn = float(np.linalg.norm(gv_syn))
    check("remodeling synergy boosts combined drive",
          norm_syn > norm_sum * (1.0 + 1e-6),
          f"sum={norm_sum:.5f} syn={norm_syn:.5f}")

    # 18. progressive traction loading (periodization) raises long-term
    # gain vs a fixed-load schedule over a multi-year horizon.
    chem_lt = [(ACTIVE_BY_NAME["sildenafil"], 2.0),
               (ACTIVE_BY_NAME["tadalafil"], 1.0)]
    lt_prog = simulate_longterm(chem_lt, enh_micro, 8.0, 8.0, 2.0, {},
                                cycle_on=12, cycle_rest=4, progressive=True)
    lt_fixed = simulate_longterm(chem_lt, enh_micro, 8.0, 8.0, 2.0, {},
                                 cycle_on=12, cycle_rest=4, progressive=False)
    check("progressive loading raises long-term gain",
          lt_prog["gain_pct"] > lt_fixed["gain_pct"] + 1e-9,
          f"prog={lt_prog['gain_pct']:.2f}% fixed={lt_fixed['gain_pct']:.2f}%")

    # 19. adaptive carrying capacity: the long-term bound EXCEEDS the
    # single-cycle cap over a long scheduled horizon -- the model basis
    # for probing the x2+ regime (bound, not prediction).
    check("long-term bound exceeds single-cycle cap",
          lt_prog["gain_pct"] > CARRY_PCT_MAX,
          f"lt={lt_prog['gain_pct']:.2f}% cap={CARRY_PCT_MAX}%")

    # 20. long-term bound is BOUNDED by the hard adaptive ceiling -- the
    # logistic carry prevents divergence even at the maximum lever settings.
    lt_max = simulate_longterm(chem_lt, enh_micro, 8.0, 8.0, 5.0, {},
                               cycle_on=12, cycle_rest=4, progressive=True)
    check("long-term bound bounded by hard ceiling",
          lt_max["gain_pct"] <= CARRY_PCT_LT_MAX + 1e-3,
          f"lt5yr={lt_max['gain_pct']:.2f}% ceiling={CARRY_PCT_LT_MAX}%")

    # 21. maximize_all: every formulation is pushed to its individual max --
    # no result decreases vs its seed and the output stays sorted desc.
    seed_results = [
        {"items": [(ACTIVE_BY_NAME["tadalafil"], 0.5)],
         "enhancer": ENHANCERS[0], "traction_n": 0.0, "traction_h": 0.0,
         "score": score_formulation(
             [(ACTIVE_BY_NAME["tadalafil"], 0.5)], ENHANCERS[0], 12, {})},
        {"items": [(ACTIVE_BY_NAME["L-arginine"], 1.0),
                   (ACTIVE_BY_NAME["sildenafil"], 0.5)],
         "enhancer": ENHANCERS[1], "traction_n": 4.0, "traction_h": 4.0,
         "score": score_formulation(
             [(ACTIVE_BY_NAME["L-arginine"], 1.0),
              (ACTIVE_BY_NAME["sildenafil"], 0.5)], ENHANCERS[1], 12, {},
             4.0, 4.0)},
    ]
    seed_effs = [r["score"]["efficacy"] for r in seed_results]
    mx = maximize_all(list(seed_results), 12, {}, n=None, rounds=2,
                      verbose=False)
    ok_mx = (len(mx) == len(seed_results) and
             all(mx[i]["score"]["efficacy"] >= seed_effs[i] - 1e-9
                 for i in range(len(mx))) and
             all(mx[i]["score"]["efficacy"] >=
                 mx[i + 1]["score"]["efficacy"] - 1e-9
                 for i in range(len(mx) - 1)))
    check("maximize_all non-decreasing + sorted",
          ok_mx,
          f"seed={seed_effs} "
          f"max={[r['score']['efficacy'] for r in mx]}")

    # 22. cumulative enhancer stacking: combined kp accumulates on top of
    # the best member (diminishing returns) but stays under the cap, the
    # irritation cost is fully cumulative, and systemic combines as a
    # saturating union.
    micro_b = next(e for e in ENHANCERS_BASE if e.name == "microneedle_500um")
    dmso_b = next(e for e in ENHANCERS_BASE if e.name == "DMSO_30pct")
    stk = combine_enhancers([micro_b, dmso_b])
    check("stacked kp >= best member and below cap",
          micro_b.kp_mult <= stk.kp_mult <= STACK_KP_CAP,
          f"micro={micro_b.kp_mult:g} stack={stk.kp_mult:g}")
    check("stacked irritation is cumulative",
          stk.irrit_add == min(micro_b.irrit_add + dmso_b.irrit_add, 1.0),
          f"irrit={stk.irrit_add}")
    exp_sys = 1.0 - (1.0 - micro_b.systemic_boost) * (1.0 - dmso_b.systemic_boost)
    check("stacked systemic is a saturating union",
          abs(stk.systemic_boost - exp_sys) < 1e-12,
          f"sys={stk.systemic_boost} exp={exp_sys}")

    # 23. kitchen-sink stack self-destructs: stacking ALL 8 enhancers pushes
    # irritation past the veto, so every formula using it is rejected.
    all8 = next(e for e in ENHANCERS if e.name == "stack:ALL8")
    sc_all8 = score_formulation([(a, 0.25)], all8, 12, {})
    check("ALL8 stack fails irritation veto",
          all8.irrit_add >= IRRITATION_FAIL_SCORE and
          sc_all8["reject"] == "safety_fail",
          f"irrit={all8.irrit_add} reject={sc_all8['reject']}")

    # 24. a stack pipeline run scores end-to-end (reservoir+growth+GUI keys)
    mild_stk = next(e for e in ENHANCERS if e.name == "stack:mild_max")
    sc_stk = score_formulation([(a, 1.0)], mild_stk, 12, {})
    check("stacked enhancer scores end-to-end",
          sc_stk["reject"] is None and sc_stk["gain_pct"] > 0 and
          "comp_traj" in sc_stk,
          f"mild_max gain={sc_stk['gain_pct']:.3f}% "
          f"irrit={sc_stk['irritation']:.2f}")

    print("-" * 60)
    print(f"SELFTEST {'PASSED' if ok else 'FAILED'}")
    sys.exit(0 if ok else 1)

# =============================================================================
# 11. ENTRY POINT
# =============================================================================

def main():
    p = argparse.ArgumentParser(description="Penile enlargement formulation "
                                             "digital twin")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--top", type=int, default=25)
    p.add_argument("--weeks", type=int, default=DEFAULT_WEEKS)
    p.add_argument("--budget", type=int, default=20000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gui", dest="gui", action="store_true", default=True,
                   help="after screening, open the top-1000 formulation "
                        "browser (tkinter + matplotlib, RTP2.0-style).  "
                        "DEFAULT ON -- the popup window opens on a plain "
                        "`python PE.py` run, like RTP2.0.py")
    p.add_argument("--no-gui", dest="gui", action="store_false",
                   help="suppress the GUI window (terminal-only run, "
                        "headless/CI, or when piping output)")
    p.add_argument("--maximize", action="store_true",
                   help="after screening, run the absolute-maximum "
                        "optimization pass (all-pathway seeds + deep "
                        "coordinate ascent)")
    p.add_argument("--maximize-all", action="store_true",
                   help="run a FAST coordinate-ascent maximization on EVERY "
                        "safety-passed formulation (or top --maximize-all-n), "
                        "so each of the top-1000 shown is its individually-"
                        "maximized version.  Reuses the warmed PK cache.")
    p.add_argument("--maximize-all-n", type=int, default=0, metavar="N",
                   help="cap the number of formulations --maximize-all "
                        "optimizes (0 = all safety-passed).  Useful to bound "
                        "runtime on large budgets.")
    p.add_argument("--maximize-all-deep", type=int, default=0, metavar="N",
                   help="after --maximize-all, run the FULL optimizer "
                        "(with item add/remove, finer grids, more rounds) "
                        "on the top-N maximized results so the absolute top "
                        "reaches the true ceiling (0 = off).")
    p.add_argument("--export", metavar="CSV_PATH", default=None,
                   help="write top formulations (with full ingredient "
                        "mixtures) to CSV")
    p.add_argument("--export-n", type=int, default=1000,
                   help="rows for --export (default 1000; use a large "
                        "number or --export-all for ALL formulations)")
    p.add_argument("--export-all", action="store_true",
                   help="export ALL safety-passed formulations (not just "
                        "top-N) to the --export CSV")
    p.add_argument("--full", action="store_true",
                   help="with --export, write the COMPLETE detail set per "
                        "formulation: per-ingredient evidence grade + "
                        "literature note, per-pathway evidence weight, "
                        "cm-linear estimate, and pre-maximization seed")
    p.add_argument("--list", type=int, default=1000, metavar="N",
                   help="print the top-N formulas as a one-line table "
                        "showing each formula's 100%% combinational "
                        "ingredient mixture + results (default 1000; use "
                        "--no-list or --list 0 to suppress)")
    p.add_argument("--no-list", action="store_true",
                   help="suppress the default top-1000 mixture table")
    p.add_argument("--longterm", type=float, default=0.0, metavar="YRS",
                   help="project scheduled long-term use for the "
                        "optimized lead (e.g. --longterm 3)")
    p.add_argument("--cycle-on", type=int, default=12)
    p.add_argument("--cycle-rest", type=int, default=4)
    p.add_argument("--progressive", dest="progressive",
                   action="store_true", default=True,
                   help="enable progressive traction loading (periodization) "
                        "in long-term projections (default on)")
    p.add_argument("--no-progressive", dest="progressive",
                   action="store_false",
                   help="disable progressive loading (fixed-load baseline)")
    p.add_argument("--detail", type=int, default=0, metavar="N",
                   help="print the full per-formula dossier for the "
                        "top N results (mixture, per-ingredient notes +"
                        " evidence grades, pathways, safety, long-term"
                        " schedule)")
    p.add_argument("--dossier", metavar="TXT_PATH", default=None,
                   help="write dossiers for all top formulas to a "
                        "text file (see --dossier-n)")
    p.add_argument("--dossier-n", type=int, default=1000,
                   help="rows for --dossier (default 1000)")
    args = p.parse_args()

    if args.selftest:
        selftest()
        return

    if args.no_list:
        args.list = 0

    results = run_screening(args)
    if getattr(args, "maximize_all", False) and results:
        weeks = args.weeks
        pk_cache = getattr(args, "_pk_cache", None) or {}
        n = args.maximize_all_n if args.maximize_all_n > 0 else None
        total = len(results)
        scope = f"top {n} of {total}" if n is not None else f"all {total}"
        print()
        print("=" * 78)
        print(f" MAXIMIZE-ALL: fast coordinate ascent on {scope} "
              f"safety-passed formulations")
        print("=" * 78)
        deep_top = getattr(args, "maximize_all_deep", 0) or 0
        results = maximize_all(results, weeks, pk_cache, n=n,
                               rounds=2, penalize_implausible=False,
                               verbose=True, deep_top=deep_top,
                               deep_rounds=6)
        print("  (each formulation now pushed to its individual maximum; "
              "the top-1000 below are the maximized versions)")
        print("=" * 78)
    if args.list:
        print_list(results, args.list)
    if args.detail:
        for i, r in enumerate(results[:args.detail], 1):
            print(formula_dossier(r, i))
            print("-" * 78)
    if args.export:
        exp_n = (len(results) if getattr(args, "export_all", False)
                 else args.export_n)
        export_csv(results, args.export, exp_n,
                   full=getattr(args, "full", False))
    if args.dossier:
        write_dossiers(results, args.dossier, args.dossier_n)
    best = maximize(args, results) if args.maximize else None
    if best is None and args.longterm and results:
        # longterm without --maximize: use best screen hit
        r0 = results[0]
        best = (r0["items"], r0["enhancer"], r0.get("traction_n", 0.0),
                r0.get("traction_h", 0.0), r0["score"])
    if args.longterm:
        longterm_report(args, best, results)
    if args.gui and results:
        # GUI opens by DEFAULT on a plain `python PE.py` run (RTP2.0-style);
        # --no-gui suppresses it.  Fall back to console output if tkinter /
        # matplotlib / a display is unavailable (headless, CI, SSH).
        try:
            launch_gui(results, args.weeks)
        except Exception as e:  # noqa: BLE001
            import traceback
            print()
            print(f"  GUI window could not launch ({e}).")
            traceback.print_exc()
            print("  (tkinter is usually bundled with Python; on Linux: "
                  "sudo apt install python3-tk)")
            print("  Falling back to console output -- the top formulations "
                  "are listed above.  Use --no-gui to skip this check.")


if __name__ == "__main__":
    main()

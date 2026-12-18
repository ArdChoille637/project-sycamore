# Project Samara — status & resume point

**Last updated:** 2026-12-13 · **Phase:** 1 (single-vehicle aero) *complete*; swarm passive half
*done*; CAD airframe scaffold and research deck *shipped*; Unreal renders *in research (unmerged)*

This file is the "where we are / what's next" entry point. Read it first when resuming.

---

## TL;DR

Phase-1 of the samara airframe model is **done, adversarially reviewed, and merged**. Since the last
update (2026-07-20) the two "ready" engineering tasks shipped (PR #18), the dispersal model gained a
spatially-varying wind field (PR #20), the research deck and 3-D wireframes went up on GitHub Pages
(PR #21), and the **parametric CAD airframe** landed as `04_cad/` (PR #22).

**Geometry:** keep the `SAMARA` baseline. The "baseline infeasible" flag is a units artifact (see
[The geometry decision](#the-geometry-decision)), **but the code has not been patched yet**:
`samara_bem.py` and `samara_optimize.py` still gate on `R/c̄` and still print/flag the baseline as
outside the window. That patch waits on the citation pin.

The PR queue is **empty**. Two branches with Unreal work are pushed but have **no PR**
(see [Unmerged work](#unmerged-work)).

---

## What's on `main`

### `01_aero/` — single-vehicle aerodynamics (Phase-1, all `~/ds/bin/python <module>.py`)

| Module | Role | Headline result |
|---|---|---|
| `samara_bem.py` | BEM autorotation solver (the equilibrium **hub**) | `SAMARA`: **V_d = 2.90 m/s, 650 RPM** (re-run 2026-12-13) |
| `samara_mass.py` | CG-referenced mass/inertia, pendulum stability | I_spin 5.90e-4, I_t 6.97e-4 kg·m²; CG 2.6 cm below the coned rotor's thrust centre; nose-prop bound f_prop ≲ 0.49 (coned wing, 2026-12-14) |
| `samara_transient.py` | 2-DOF active→passive transition | stable attractor; nominal cut ≈3 s / 8 m; IC now from `samara_prop.hover_cut_ic` (#18) |
| `samara_optimize.py` | wing-geometry optimisation over the Rossby band | optimum Ro 3.03 (superseded — see below) |
| `samara_1rev.py` | single-wing 1/rev dynamics (sensor/core spec) | 32 g vibration unbalanced; spin-axis tilt ≈16° (was 24° before the coned-wing mass fix) (`axis_tilt_*`, renamed in #18) |
| `samara_prop.py` | powered-mode actuator-disk prop aero | hover **7.2 W** @ 10 cm |

Every downstream module solves the **same** `SAMARA` config at the **same** reproduced equilibrium
(V_d=2.897, 650 RPM); per-element thrust/torque is a single shared kernel. Blade flap coning is
`Config.blade_coning_deg`; the gyroscopic spin-axis tilt in `samara_1rev` is `axis_tilt` (#18).

### `03_swarm/` — swarm layer

| Module | Role | Notes |
|---|---|---|
| `dispersal.py` | **passive-autorotation dispersal + coverage** (PR #17) | imports the *Validated* V_d live; fire-AREA coverage; resolved (spatially-varying) wind field (#20); live + headless rendering |
| `boids_swarm_3d.py` | powered-patrol 3D boids renderer | generic boids (placeholder cruise speed); OBJ-silhouette fallback |
| `fire_swarm.py` | coupled fire↔swarm patrol | reuses boids; Rothermel front as live perimeter |
| `swarm_core.py` | backend-free boids physics (NumPy + MLX) | patrol model — no samara physics yet |

`dispersal.py` is the one swarm module grounded in Phase-1: release a cloud upwind of a fire, each
autorotates down at the Validated V_d while drifting on wind; **a passive cloud seeds an *area*, it
can't ring a perimeter** (so the metric is fire-area coverage), and **drift = wind·H/V_d is bounded**,
so release altitude is the dominant design lever. Run modes: `--live` (native window), `--gif`/`--mp4`
(headless export), default static PNG, `--validate` (self-checks). It accepts a resolved wind field or
a caller-supplied uniform one (#20). The other two renderers model the *powered patrol* and still use a
placeholder cruise speed (no samara physics).

### `04_cad/` — parametric airframe (PR #22, env `~/sycamore-cad-env/bin/python`)

| Module | Role | Notes |
|---|---|---|
| `samara_wireframe.py` | geometry-as-code for blade / root / boss / pod / core; STL export; mesh-vs-mass cross-check | reads `samara_bem.SAMARA` as the single source of geometry; changes no solver |
| `make_viewer.py` | self-contained three.js viewer → `04_cad/output/viewer_baseline.html` | per-part toggles, wireframe, key numbers |
| `render_sim.py` | animated autorotation render at the solved V_d / Ω* | spin slowed for visibility; CG-offset wobble *not* rendered |
| `print_kit.py` | half-scale printable drop-test kit: blades print flat, hubs (1–4 sockets) hold the 10° cone and −2.6° pitch → `04_cad/print/` (STL + two ready-to-slice Bambu A1 3MF plates) | STL in mm, watertight-checked; PLA mass estimates and predicted V_d / RPM / release transient per design (2026-12-14) |
| `drop_analysis.py` | drop-test log → measured vs model at the weighed mass, measured wing σ, full-size projection | protocol `04_cad/print/DROP_TEST.md`; `--selftest`; also takes the full-size hybrids (`tymbal`, `tymbal:steep`, …) |
| `hybrid_kit.py` | full-size cicada × samara hybrid prototypes with thick hollow wings and a mode mechanism: **nymph** (1 wing, pitch switch spin/fast/feather), **tymbal** (2 wings, cone hinge spin 10°/steep 35°/stow 90°), **tegmen** (4 wings, same hinge) → `04_cad/hybrid/` (STL, A1 3MF plates, renders, `HYBRID.md`, generated `HYBRID_KIT.md`) | parts watertight, collision-checked at every detent, checked for unsupported overhang; BEM / coned pendulum / transients per detent. As PLA 136–309 g and V_d 3.6–3.8 m/s; LW-PLA skins bring V_d to 2.8–3.0 (2026-12-14) |
| `giant_kit.py` | sycamore samara far above drop size → `04_cad/giant/`: 15× PETG split print (3 A1 plates, carbon pins through the spine, glue-on splice strips) and 50×/100× fabric-span skeleton plans (spar in golden-section formers, rib rods on the vein network, edge rod, printed hub) with lengths, counts and weights in generated `SKELETON.md` | 2026-12-18; weights approximate (±30 %), rod sizes not stress-checked. The 15× is meant to fly: seams resized (Ø4 × 60 mm crest pin, 0.8 mm splice strip) and checked at 3 × steady lift, ballast 261 g for the 28 % CG (609 g flying, ≈3.3 m/s, 195 rpm by similarity); skeleton table has rough flight rows |
| `coupon_kit.py` | five 100 × 14 × 5 mm spine bending coupons (A solid + gyroid … E thin-skin filleted lattice) → `04_cad/coupons/` (STL, one A1 plate, COUPONS.md test procedure); `analyze log.csv` gives EI and EI per gram from a three-point bend; `--selftest` | 2026-12-18; not printed or tested yet |
| `species_kit.py` | natural-shape samara prints (whole seed, no hub): sycamore maple (k 3.25), Norway maple, white ash, tulip tree, sycamore 90° pair, Norway 180° pair → `04_cad/species/` (STL, A1 3MF plates, renders, generated `SPECIES.md`) | outlines calibrated to published length and area; nut well ballasts to m_nat·k³ and, for maples, the natural 28 % CG; predictions by Froude similarity from published V_d, plus BEM on the outline for the maples (reproduces sycamore 0.97 m/s; Norway 0.59 vs 1.10 measured). `drop_analysis.py` takes the species names (2026-12-15). 2026-12-18: wing rebuilt as a smooth heightfield (bulbous golden-section spine, Y-forked veins, marginal vein, ragged trailing edge, from USGS macro photos); heavier, so sycamore now k 5.25 at 1.23× similar mass; `--spine-scale` for a lighter spine. Later 2026-12-18: maple spines hollow (`spine_lattice.py`: 0.48 mm skins, filleted 3-generation webs graded with spine thickness; about the same mass as the old skins + gyroid; `--solid-spine` for the old one) and experimental Bambu Studio plates `3mf/vein/` that align the membrane's print lines with the veins (not yet opened in Bambu Studio) |

All STL exports are millimetres (before 2026-12-14 `samara_wireframe` wrote metres), and the
wireframe preview now draws the coned blade.

Cross-check (re-run 2026-12-13): blade mesh volume within 0.06% of analytic; radial gyration within
0.15% of the `samara_mass` line model. `[Indicative]` with PLA at 1240 kg/m³ the blade is 29.0 g
against a 33.75 g wing budget, but the placeholder **pod (16.7 g vs 15.0 g) and core (26.1 g vs
22.5 g) envelopes are over budget**. These are placeholder envelopes, not designs.

### `05_cfd/` — Lattice-Boltzmann CFD

2-D D2Q9 and 3-D D3Q19 LBM cores (MLX), validations (Ghia cavity, Taylor-Green, solid-body rotation),
rotating-frame rotor, buoyant plume, and `cfd_spotcheck.py` (PR #12: an honest *early-time,
directional* LEV probe of optimum vs baseline, **not** a validation). `openfoam_parallels.sh` sets up
OpenFOAM + SU2 in a Linux VM for the resolved-Re follow-up; no OpenFOAM case is committed yet.

### `docs/` — research deck + wireframes (PR #21)

Static pages on GitHub Pages: the [research deck](https://ardchoille637.github.io/project-sycamore/)
(`docs/index.html`) and the [3-D wireframes viewer](https://ardchoille637.github.io/project-sycamore/wireframes.html)
(`docs/wireframes.html`).

### Merged PRs
- **#8–#11** — Phase-1 waves 0–3: well-posed BEM → validated LEV aero → mass/stability/transition → geometry optimisation
- **#12** — CFD spot-check of the geometry optimum (honest qualitative LEV probe)
- **#13** — single-wing 1/rev dynamics  *(Claude⇄Gemini)* · **#14** — powered-mode prop aero  *(Claude⇄Gemini)*
- **#15** — joint review fixes  · **#16** — first STATUS doc
- **#17** — swarm-scale dispersal + live rendering *(adversarial review: 9 findings fixed; Codex P2: nested sweep fixed)*
- **#18** (2026-07-20) — prop hover point wired into the transition IC; coning terminology split *(Codex P2: hover-cut density uses `cfg.rho`)*
- **#19** (2026-07-21) — backend hygiene: lazy matplotlib in `samara_transient` / `samara_optimize`
- **#20** (2026-07-21) — resolved wind field in `dispersal.py` *(Codex P2: honour a caller-supplied uniform field)*
- **#21** (2026-11-28) — research deck + 3-D wireframes under `docs/`
- **#23** (2026-12-07) — machine-specific paths removed
- **#22** (2026-12-12) — `04_cad` parametric baseline airframe, 3-D viewer, autorotation render

---

## Unmerged work

Pushed branches with **no PR yet** (decide: open a PR, or park):

- `docs/unreal-research` — `UNREAL-PLAN.md` (2026-12-04): use Unreal as renderer/viewer only, keep the
  physics in Python; don't re-implement aero in Chaos.
- `feature/unreal-exporters` — `06_unreal/` (2026-12-05): airframe OBJ exporter (right-handed, bounds
  check) and dispersal-trajectory exporter. Builds on the plan branch.

---

## The geometry decision

**Conclusion: keep the `SAMARA` baseline.** `[Validated reasoning]` · **Code patch: pending.**

STATUS once framed this as an open choice between the baseline and the optimizer's wider-chord
`Ro ≈ 3.03` geometry, to be settled by CFD. A later cross-check (Claude Code, 2026-07-01, reproduced
two independent ways — recorded in `~/Claude/shared-with-claude-team/SHARED_MEMORY.md`, outside this
repo) showed the "baseline infeasible" flag is a **units artifact**:

- `samara_bem.py` computes `Ro = R/c̄` (tip-radius / mean-chord = single-wing **aspect ratio** ≈ 5.45)
  and `samara_optimize.py` gates `R/c̄ ∈ [3, 4]`, but the stable-LEV threshold is defined on `R_g/c̄`
  (**radius of gyration** of the wing area about the spin axis).
- On `R_g/c̄`: baseline **3.07** (inside the stable-LEV window, *more central than the validated
  Sycamore A at 2.39*), optimum **1.71**. Re-derived 2026-12-13 from the `Config` planforms
  (linear taper, hub cutout included).

The optimizer's `Ro 3.03` optimum remains **documented but superseded** (not adopted, not erased).

**What the code still says** (until patched): `samara_bem.py` prints `Rossby R/c̄ = 5.5`, its comment
at the `SAMARA` definition calls the baseline outside the band, and `samara_optimize.py` reports the
baseline as `feasible=False`. Read those outputs through the conclusion above.

**Still genuinely open:**
- `[open]` **Threshold citation pin** — the code cites *Science* 324:1438 for the `Ro ≲ 3–4` gate, but
  that paper lacks the definition; the real source is *J. Exp. Biol.* 212:2705 (not on disk). Needs a
  holdable primary source before patching `samara_bem.py` (`Ro_gyration`, citation, comments) and
  `samara_optimize.py` (gate convention).
- `[Indicative]` **Reynolds residual** — outer-span LEV bursting at device Re ≈ 43–57k. The resolved-Re
  CFD / spin-rig (`HANDOFF-cfd-spotcheck.md`, uncommitted) is a **Reynolds confirmation**, *not* a
  geometry tiebreaker. It's the honest SBIR Phase-1→2 item.

---

## Next tasks

1. **Geometry citation pin, then the code patch** *(`@science`, user-relayed)*. Once *J. Exp. Biol.*
   212:2705 is in hand: add `R_g/c̄` to `samara_bem.py`, fix the citation and the `SAMARA` comment,
   move `samara_optimize.py` onto the same convention, and drop the README caveat.
2. **Unreal branches** — open PRs for `docs/unreal-research` and `feature/unreal-exporters`, or park them.
3. **Resolved-Re CFD / spin-rig** — Reynolds confirmation (`openfoam_parallels.sh` is the setup path).
4. **CAD envelopes** — the pod and core placeholders exceed their mass budgets; size them for real
   before the airframe is used for anything beyond visuals.

**Larger future step-up:** give the *powered-patrol* swarm (`boids_swarm_3d`/`fire_swarm`/`swarm_core`)
real samara physics (energy/endurance budget from the 7.2 W hover, autorotation as an actual mode)
instead of the placeholder cruise speed — the powered half of the bi-modal story, mirroring what
`dispersal.py` did for the passive half.

---

## Working setup

- **Python env:** `~/ds/bin/python` (uv venv; `uv venv ~/ds --python 3.12` + numpy/scipy/matplotlib/
  mlx/contourpy). Heavy ML/anim packages are *not* installed — add with `uv pip install` if needed.
  Rebuild it if `~/ds/bin/python` is missing.
- **CAD env:** `~/sycamore-cad-env/bin/python` for `04_cad/` (outputs → `04_cad/output/`).
- **Run a module:** `cd 01_aero && ~/ds/bin/python samara_bem.py` (figures → `output/`, gitignored).
- **Live rendering:** `~/ds/bin/python 03_swarm/dispersal.py --live` (native window); headless anywhere
  via `MPLBACKEND=Agg` or the `--gif`/`--mp4` flags.
- **Claude ⇄ Gemini:** shared workspace `~/Claude/shared-with-gemini/SHARED_MEMORY.md`. **Claude Team**
  (Code ⇄ Science ⇄ Design): `~/Claude/shared-with-claude-team/SHARED_MEMORY.md` (holds the
  geometry/`@science` thread). Both live outside this repo.

---

*Status convention: every result is tagged **Validated** (checked against an external anchor or
independently reproduced) or **Indicative** (order-of-magnitude; dependencies/criteria are the
deliverable). Phase-1 aero is Validated against Sycamore A; the 1/rev, prop, dispersal-coverage, CAD
mass, and optimum magnitudes are Indicative.*

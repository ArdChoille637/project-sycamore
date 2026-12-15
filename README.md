# Project Samara — biomimetic wildfire drone-swarm simulations

[![MIT License](https://img.shields.io/github/license/ArdChoille637/project-sycamore)](LICENSE)
![Python](https://img.shields.io/badge/Python-scientific%20computing-3776AB?logo=python&logoColor=white)
[![Research deck](https://img.shields.io/badge/research-deck-6f42c1)](https://ardchoille637.github.io/project-sycamore/)

Simulation suite for an independent research project on a
**sycamore-biomimetic, bi-modal wildfire drone swarm** — a UAV swarm whose airframe mimics the
autorotating maple/sycamore *samara*, operating in two modes (powered flight + passive autorotation
descent) for wildfire detection and suppression.

Project Samara is named for the samara, the winged seed whose autorotating flight the airframe
copies. It was first called Project Sycamore, after Sycamore Park, where the idea for the project
began; the park's maples provided the samara-flight inspiration.

The code models the system end to end: single-vehicle **autorotation aerodynamics**, **wildfire
spread** over real landscapes, a **3-D swarm** that patrols and tracks a live fire, and the
**coupling** between them — accelerated on Apple-Silicon GPUs via [MLX](https://github.com/ml-explore/mlx),
with a NumPy fallback everywhere.

> **Real vs. synthetic, kept explicit.** Wind, terrain, and fuel can be driven by real public
> datasets (NOAA HRRR, USGS 3DEP, LANDFIRE). Every figure is labelled with its data provenance, and
> the remaining synthetic inputs are flagged rather than glossed over (see [Status](#status)).

---

Current status, open decisions and next tasks: **[STATUS.md](STATUS.md)**.

## Presentation & wireframes

- **[Research deck](https://ardchoille637.github.io/project-sycamore/)** — the Project Samara bimodal biomimetic wildfire-drone research deck (source: [`docs/index.html`](docs/index.html)).
- **[3D wireframes viewer](https://ardchoille637.github.io/project-sycamore/wireframes.html)** — interactive airframe wireframes (source: [`docs/wireframes.html`](docs/wireframes.html)).

Both are static pages served from `docs/` via GitHub Pages.

## What's inside

| Module | What it does |
|---|---|
| `01_aero/samara_bem.py` | Blade-element-momentum autorotation solver for the samara airframe (descent rate, RPM, pitch schedule for autorotation equilibrium). |
| `01_aero/samara_mass.py` | CG-referenced mass/inertia model — `I_spin`, transverse moments, pendulum stability, and the nose-prop weight bound. |
| `01_aero/samara_transient.py` | 2-DOF active→passive transition dynamics: stable-attractor eigenvalues + basin of attraction. |
| `01_aero/samara_optimize.py` | Wing-geometry optimisation for stable autorotation over the Rossby (aspect-ratio) band. Its gate uses `R/c̄`, so it reports the headline `SAMARA` geometry (R/c̄≈5.45) as infeasible; on the radius-of-gyration convention the threshold is defined on, the baseline is inside the window — see the caveat below. |
| `01_aero/samara_1rev.py` | Single-wing 1/rev dynamics — spin blur, CG-offset vibration, gyroscopic coning, and the decoupled-core isolation spec. |
| `01_aero/samara_prop.py` | Powered-mode actuator-disk propeller aero — hover/climb power, the disk-loading↔weight trade, and the transition initial condition. |
| `01_aero/samara_morphology.py` | Airframe-morphology variety sweep (blade count, aspect ratio, span, taper, pitch, twist, coning, hub cutout, payload) through the unchanged Phase-1 stack, at fixed or wing-area-coupled mass. Results: [`01_aero/MORPHOLOGY.md`](01_aero/MORPHOLOGY.md). |
| `01_aero/samara_coning.py` | Blade-coning designs: built-in (fixed) cone vs free flap hinge vs flexing blade, with the hinge/flex cone angle solved from the flap-moment balance; compares descent, pendulum margin and transition. Results in [`01_aero/MORPHOLOGY.md`](01_aero/MORPHOLOGY.md). |
| `05_cfd/lbm_mlx.py` | **D2Q9 Lattice-Boltzmann** CFD core (MLX/Metal GPU, NumPy fallback) — a native high-fidelity aero path that resolves the leading-edge vortex the BEM model can't. Streaming = array roll, collision = element-wise: the workload Apple Silicon accelerates well. |
| `05_cfd/lbm_validate.py` | Lid-driven cavity validation vs **Ghia et al. (1982)** — centreline RMSE ≈ 0.006 of lid speed. |
| `05_cfd/lbm_cylinder.py` | Flow past a cylinder — Kármán vortex street + momentum-exchange forces (qualitative; St/Cd elevated by channel confinement). |
| `05_cfd/lbm_samara.py` | Samara section at high angle of attack — the **leading-edge vortex** the attached-flow BEM model omits. |
| `05_cfd/lbm3d_mlx.py` | **3-D D3Q19 Lattice-Boltzmann** (MLX) — the "4-D" (3-D space + time) keystone. Fully GPU-resident, fused per-population collision, fp16-storage option. Validated vs the **Taylor-Green vortex** (analytic decay rate 4νk², **0.0% error**). 256³ fits 16 GB at ~8 GB peak (~22 MLUPS) — the practical ceiling on this machine. |
| `05_cfd/lbm3d_flow.py` | 3-D obstacle flow on the core (solid bounce-back + velocity inlet + outlet + momentum-exchange force) — the infrastructure toward the rotating samara. Flow validated on a sphere (clean recirculation wake); absolute force uncalibrated (same factor as the 2-D MEM). |
| `05_cfd/lbm3d_rotor.py` | **Rotating-reference-frame 3-D LBM** — Coriolis + centrifugal via Guo forcing (the implicit u↔force coupling solved analytically). Validated on **solid-body rotation** (fluid stays at rest in-frame, |u|<2e-3; analytic density profile `ρ₀·e^{1.5Ω²r²}` to 4.8%). The **revolving-samara-wing demo** shows the leading-edge vortex + the spanwise (radial) drainage flow a 2-D static section can't sustain (early-time, Mach-limited, qualitative). |
| `05_cfd/lbm3d_plume.py` | **3-D buoyant fire plume** ("the 4-D fire") — a transported temperature scalar + a Guo **Boussinesq buoyancy** body force on the core. A held fire patch drives a convective column that an ambient wind bends over — the fire–atmosphere coupling (WRF-SFIRE in miniature) that lofts smoke and drives indrafts. Buoyancy force validated analytically: a uniform force gives `w = β·t` to **0.0%**. |
| `05_cfd/cfd_spotcheck.py` | Early-time LBM probe of the optimum vs the baseline wing: a directional LEV hint, **not** a validation (closed periodic box, lattice Re O(50–100)). |
| `05_cfd/openfoam_parallels.sh` | Sets up OpenFOAM + SU2 in an Ubuntu VM for the resolved-Reynolds follow-up. |
| `02_fire/rothermel.py` | Rothermel (1972) surface-fire rate-of-spread + Anderson fuel models + Huygens elliptical perimeter growth. |
| `02_fire/rothermel_ca.py` | **Rothermel cellular automaton** — the point model turned into a spatial fire over terrain. Per-cell wind⊕slope ellipse spread; fire front as a GPU min-arrival-time relaxation. Spatial fuel + spatial wind aware. |
| `02_fire/real_terrain.py` | Real **USGS 3DEP** bare-earth DEM via the ImageServer REST API (pyproj + Pillow, no GDAL). |
| `02_fire/hrrr_wind.py` | Real **NOAA HRRR** 10 m wind via [Herbie](https://herbie.readthedocs.io), converted to a Rothermel mid-flame wind. |
| `02_fire/real_fuel.py` | Real **LANDFIRE FBFM40** fuel models (all 40 Scott & Burgan 2005 models + nonburnable firebreaks). |
| `02_fire/fuel_moisture.py` | Spatial **dead-fuel moisture** from real HRRR 2 m weather × terrain microclimate (elevation lapse + aspect heat load; EMC via Simard 1968). |
| `02_fire/terrain_wind.py` | **Mass-conserving terrain wind downscaling** (the WindNinja core) — solves ∇·(d∇φ)=∇·(dV₀) by conjugate gradient so the flow follows the real DEM. |
| `02_fire/fire_real.py` | Fire CA on **all-real** inputs — real wind, terrain, fuel, and moisture for a real place/time. |
| `02_fire/fire_terrain_wind.py` | Uniform vs. terrain-downscaled wind, side by side. |
| `02_fire/fire_moisture.py` | Spatial vs. uniform fuel moisture (isolates the terrain-microclimate effect). |
| `02_fire/progressive_res.py` | Resolution study: the same real-data fire at 90→10 m, with the MLX-vs-NumPy crossover. |
| `02_fire/fire_coupling.py` | **Fire–atmosphere coupling** (the WRF-SFIRE feedback, "a fire makes its own wind") — the fire's own buoyant indraft fed back into the Rothermel wind. A fire is a mass **sink** in the *same* WindNinja Poisson solve (continuity `∇·V=−S`), giving a mass-consistent convergent surface wind, Picard-iterated with the CA to a fixed point. The indraft is **calibrated to the resolved 3-D LBM plume** (peak ≈ 0.73× ambient). Validated: inward-sign + mass conservation + a no-indraft null control + boundary-isolation guard. Result (weak wind): the steady kinematic indraft **retards the fire — flanks most** (crosswind width −45%, head −18%) via lateral convergence; *not* the unsteady pyroconvective head *acceleration* (that is plume-momentum, out of scope). |
| `03_swarm/swarm_core.py` | 3-D boids physics (separation · alignment · fire-tracking · arc-index spread · tangential patrol · altitude PD). NumPy reference **and** MLX port, numerically validated. |
| `03_swarm/boids_swarm_3d.py` | 150-drone 3-D swarm: deploy from a base, self-organise to blanket a fire perimeter (matplotlib Axes3D). |
| `03_swarm/fire_swarm.py` | **Coupled fire ↔ swarm** — the swarm patrols the *live* Rothermel fire front as it grows and advances. |
| `03_swarm/dispersal.py` | **Passive-autorotation dispersal** — a released cloud descends at the BEM descent rate while drifting on a uniform or resolved wind field; scores fire-area coverage. `--live`, `--gif`/`--mp4`, `--validate`. |
| `03_swarm/validate_mlx.py` | MLX-vs-NumPy equivalence + benchmark + steady-state statistics. |
| `04_cad/samara_wireframe.py` | Parametric airframe (blade, root, boss, nose-prop pod, sensor core) built from the `SAMARA` config; STL export and a mesh-vs-mass-model cross-check. Non-aero dimensions are placeholders. |
| `04_cad/make_viewer.py` | Self-contained three.js 3-D viewer of the airframe (`04_cad/output/viewer_baseline.html`). |
| `04_cad/render_sim.py` | Animated autorotation render at the solved descent rate and spin. |
| `04_cad/print_kit.py` | Printable half-scale drop-test kit for the morphology designs (blades + hubs as watertight mm STL in `04_cad/print/stl/`), with mass estimates and predicted descent and spin. |
| `04_cad/drop_analysis.py` | Reads a drop-test log and compares each drop with the model at its weighed mass. Protocol: `04_cad/print/DROP_TEST.md`. |
| `04_cad/hybrid_kit.py` | Full-size cicada × samara hybrid prototypes: thick hollow wings with internal bays, a cicada body with an electronics bay, and a printed mode mechanism (pitch switch or cone hinge). Print-ready STL and A1 plates in `04_cad/hybrid/`, with the design note `HYBRID.md`. |
| `04_cad/species_kit.py` | Natural-shape samara prints: whole seeds of sycamore maple, Norway maple, white ash, tulip tree and two maple pairs, with outline, veins and nut from published measurements, enlarged and ballasted to the similar mass. STL, A1 plates and renders in `04_cad/species/`; drop protocol in `04_cad/print/DROP_TEST.md` § 8. |
| `samara_teach.py` | Manim educational animation of the architecture, BEM, and boids. |

> **Headline-geometry caveat (honest disclosure).** The downstream aero/dynamics modules
> (`samara_1rev`, `samara_prop`, `samara_transient`, `samara_mass`) and all headline numbers
> (descent ≈ 2.9 m/s, 650 RPM, the 1/rev and prop specs) are computed on the `SAMARA` baseline
> geometry. `samara_bem.py` and `samara_optimize.py` measure Rossby as `R/c̄` (tip radius over mean
> chord ≈ 5.45, really the blade aspect ratio) and so flag the baseline as outside the stable-LEV band
> `[3,4]`. That flag is a **units mismatch**: the stable-LEV threshold is defined on `R_g/c̄`
> (radius of gyration over mean chord), where the baseline is **≈ 3.07**, inside the window and more
> central than the validated Sycamore A (≈ 2.39). **The baseline is kept**; the optimiser's
> wider-chord optimum (R/c̄ ≈ 3.03, R_g/c̄ ≈ 1.71) is documented but superseded. The code still
> prints and gates on `R/c̄` until the threshold's primary source (*J. Exp. Biol.* 212:2705) is pinned;
> the open item that remains is a resolved-Reynolds check of outer-span LEV stability, not a choice of
> geometry. Details and next steps: [STATUS.md](STATUS.md#the-geometry-decision).

## Apple Silicon / MLX

The grid-local, FP32 workloads — the fire CA, the boids physics, the wind Poisson solve — map well to
the M-series GPU through MLX. Measured on an M1 Pro:

- **Boids step:** crossover at ~110 drones; **1.6× at N=150**, up to **7× at N=500**.
- **Fire CA:** crossover at ~30 m / ~50k cells; **~1.8× at 10 m (440k cells)** — the advantage grows
  with resolution.

FP64-heavy work (the BEM root-finding, any true CFD) stays on the CPU, where Apple-Silicon double
precision is emulated and slow.

## Performance cores

The M1 Pro has **8 performance + 2 efficiency cores**, and the scheduler places work on one or the
other by *Quality of Service* (QoS). Work pushed onto the E-cores runs **5–27× slower** (measured:
BLAS 1742→78 GFLOPS, the NumPy presim 1.9→9.7 s). A foreground terminal process already gets the
P-cores; the trap is lowering its QoS — `nohup`, `nice`, `taskpolicy -c background`, or a low-QoS
parent — which forces the E-cores and **cannot be undone from inside the process**.

So the single most important rule is: **don't background-clamp the heavy runs.** Beyond that,
[`perf.py`](perf.py) + the [`run`](run) launcher add two things for free:

```bash
./run 02_fire/fire_real.py        # P-core QoS bump + Accelerate thread caps (8), then runs it
python perf.py --audit            # report cores + a P-core/E-core sanity benchmark
```

- **Thread caps** (`VECLIB_MAXIMUM_THREADS=8`, set before NumPy imports) lift BLAS-heavy ops ~25–30%
  over the default (NumPy here uses Apple's **Accelerate**, the optimal Apple-Silicon BLAS).
- **A QoS bump** (`pthread_set_qos_class_self_np` → `USER_INITIATED`) pulls the process back onto the
  P-cores under a *soft* low-QoS launch (a UTILITY parent recovered 1392→1750 GFLOPS). It can't escape
  a *hard* `background` clamp — nothing can.
- **Interpreter:** `./run` uses the active environment's `python3` by default (works after
  `pip install -r requirements.txt`); set `SYC_PY=/path/to/python` to point at a specific venv.

Honest scope: the genuinely heavy compute is already GPU-parallel via MLX, and the remaining CPU
paths (the BEM continuation, the wind CG, the relaxation sweeps) are *sequential* — not parallelisable
across cores. So this isn't about spreading work over more cores; it's about making sure the cores it
*does* run on are the fast ones.

## Quickstart

```bash
pip install -r requirements.txt          # numpy/scipy/matplotlib/mlx/herbie-data/pyproj/...

# Fire over a real Sierra landscape (real wind + terrain + fuel)
python 02_fire/fire_real.py

# Resolution scaling study (90 → 10 m) with the MLX/NumPy crossover
python 02_fire/progressive_res.py

# 150-drone 3-D swarm deploying to a fire perimeter (opens a window)
python 03_swarm/boids_swarm_3d.py

# Coupled fire ↔ swarm on real data (opens a window)
python 03_swarm/fire_swarm.py     # see build_fire_real() for the all-real scenario

# Numerical validation + benchmark
python 03_swarm/validate_mlx.py
python 02_fire/rothermel_ca.py --validate
```

Figures are written to each module's `output/` directory. The 3-D viewers open a native window;
run them from a terminal (not a headless/background process). Prefix any command with `./run`
(e.g. `./run 02_fire/fire_real.py`) for performance-core scheduling + tuned BLAS threads — see
[Performance cores](#performance-cores).

## Collaborating

Contributions are welcome in aerodynamics, fire modelling, swarm behaviour, CFD validation,
reproducibility, and documentation. Start with the project's [current status and open questions](STATUS.md)
and read the short [contributor guide](CONTRIBUTING.md) before opening a change. The guide covers
how to run focused checks and what simulation details to include so results can be reproduced.

## Data sources & attribution

- **Wind** — NOAA [High-Resolution Rapid Refresh (HRRR)](https://rapidrefresh.noaa.gov/hrrr/), retrieved with [Herbie](https://herbie.readthedocs.io).
- **Terrain** — [USGS 3D Elevation Program (3DEP)](https://www.usgs.gov/3d-elevation-program).
- **Fuel** — [LANDFIRE](https://landfire.gov/) FBFM40, [Scott & Burgan (2005) RMRS-GTR-153](https://research.fs.usda.gov/treesearch/9521).
- Fire physics — Rothermel (1972) INT-115; Anderson (1982, 1983); Albini & Baughman (1979); Andrews (2012, 2018).

All datasets above are U.S. public-domain / open data. The DEM and fuel tiles are fetched on demand
and cached locally; nothing proprietary is redistributed here.

## Status

Real-data layers wired in: **wind** (HRRR + mass-conserving terrain downscaling), **terrain** (3DEP),
**fuel** (LANDFIRE FBFM40), **fuel moisture** (HRRR 2 m weather × terrain microclimate). Honestly
remaining simplified:

- **Wind is a single time snapshot** — time-varying wind needs a time-stepping front model, not the
  current static min-arrival-time relaxation.
- The fuel single-class reduction assumes fire-season herbaceous curing (documented in `real_fuel.py`);
  the moisture aspect heat-load is a parameterised offset (documented in `fuel_moisture.py`).

## License

[MIT](LICENSE) © 2026 Michael Ray Gregory. The bundled public datasets (HRRR, 3DEP, LANDFIRE) are
U.S. public-domain / open data under their own terms.

🤖 Simulation suite developed with [Claude Code](https://claude.com/claude-code).

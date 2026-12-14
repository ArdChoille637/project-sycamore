# Airframe-morphology variety sweep — results (2026-12-14)

`samara_morphology.py` runs ~70 airframe shapes through the existing Phase-1 stack
(`samara_bem` equilibrium, `samara_transient` engine-cut transition, `samara_mass`
conventions generalised to n blades, `samara_1rev` hub orbit) **without changing any solver**.
Tier: **Indicative**. The trends and orderings are the result. Absolute numbers far from the
validated anchor are not.

Reproduce (about 4 min each on 4 cores):

```bash
cd 01_aero
python samara_morphology.py --validate        # 4 self-checks (baseline parity, n=1 inertia = samara_mass, R_g/c̄ = STATUS values)
python samara_morphology.py --mass fixed      # every design at 75 g: aerodynamics only
python samara_morphology.py --mass coupled    # wing mass scales with wing area (default)
```

Full tables: `output/morphology/morphology_{fixed,coupled}.md` (plus `.csv` and `.png`).

## Test matrix

| family | values (baseline in **bold**) |
|---|---|
| named designs | **baseline**, superseded optimum (chord ×1.8, θ −2.5°), Sycamore A planform scaled to R 30 cm, twin / tri / quad (baseline blade ×2/3/4) |
| blade count | **1**, 2, 3, 4 |
| chord scale (aspect ratio) | 0.6, 0.8, **1.0**, 1.2, 1.4, 1.6, 1.8, 2.0 |
| span R [cm] | 20, 25, **30**, 35, 40 |
| taper c_tip/c_root (c̄ held) | 0.25, **0.375**, 0.6, 1.0, 1.5 |
| pitch θ [°] | −1, −2, **−2.6**, −4, −6, −8 |
| linear twist tip−root [°] | −4, −2, **0**, +2, +4 |
| blade coning β [°] | 0, 5, **10**, 15, 20 |
| hub cutout r_hub/R | 0.08, **0.15**, 0.22, 0.30 |
| payload (non-wing) mass [g] (coupled only) | 20, 30, **41.25**, 60, 80, 110 |
| 2-D map | blade count {1,2,3,4} × chord scale {0.6, 1.0, 1.4, 1.8} |

The two mass modes answer different questions. In **fixed** mode every shape weighs 75 g,
which isolates the aerodynamics. In **coupled** mode the all-up mass is
`41.25 g payload + σ·wing area`, with σ = 2.4 kg/m² taken from the baseline budget
(33.75 g of wing), so the baseline stays at exactly 75 g. That is closer to a solid
printed blade.

## Findings

**1. Aerodynamically, blade count is the biggest lever.** At 75 g, going from 2 to 3 to 4 blades
cuts V_d by 17, 24 and 30 % (2.90 → 2.02 m/s). It also removes the single-wing 1/rev hub
vibration (32 g → 0), shortens settling after the engine cut (2.9 → 2.0 s) and cuts the altitude
lost in that transition (8.0 → 3.8 m). With 3 or more blades the spin axis becomes the *maximum*
principal axis, so the rigid body is spin-stable. With 1 or 2 blades it is the intermediate axis,
the tennis-racket case `samara_mass` describes.

**2. Span is the second lever, and the only one that survives mass coupling.** Changing R by
±10 cm moves V_d by +37 % / −19 % at fixed mass and +27 % / −13 % when coupled, because disk
area grows faster than wing mass. At R = 40 cm the R_g/c̄ value passes 4, which is the soft
stable-LEV edge.

**3. Planform details are second order for descent.** Taper, twist, coning and hub cutout each
move V_d by 4 % or less. Taper and twist mostly shift RPM: going from taper 0.25 to 1.5 drops it
by about 18 %. That matters for regenerative harvesting and the sensor strobe, not for loiter time.

**4. The baseline pitch is already at the descent minimum.** V_d bottoms out between θ −2° and
−2.6°. A shallower pitch (−1°: +14 %) or a steeper one (−8°: +47 %) both descend faster.

**5. Once wing mass scales with area, wider chords and extra blades stop paying off.** In
coupled mode every named design lands between 2.90 and 3.10 m/s. The quad weighs 176 g and
descends 7 % *faster*. The superseded optimum weighs 102 g and descends 3 % faster than the
baseline. Extra wing area buys lift, but it also buys the same proportion of weight. The
remaining multi-blade gains are dynamic: no 1/rev, about 1.2 s settling and about 3 m altitude
lost. Only span, or a lighter payload (20 g payload gives −15 % V_d), lowers descent in this mode.

**So whether a multi-blade or wide-chord morphology is worth it depends on wing areal
density σ.** With a solid PLA blade (σ ≈ 2.4 kg/m²) it is not, except for the
vibration and transition benefits. A lighter wing (a shell, or film on spars) moves
the result toward the fixed-mass column, where a 3-blade rotor gives −24 %. The next useful
measurement is σ for a real wing build.

For mission context, the swarm parameter study in the project files (`summary.txt`, outside the
repo) shows the share of fire edge seen rising from 5.3 % at a sink rate of 2.9 m/s to 13.4 % at
1.2 m/s. No morphology tested here gets below about 1.6 m/s, even at fixed mass.

## Caveats

- **BEM tier.** Multi-blade rotors enter only through n_blades in the blade loading and in the
  Prandtl tip loss. Blade–wake interaction and LEV interference between blades are not modelled.
  A 2–4 blade autorotor is also no longer a samara: it becomes an autogyro rotor, which changes
  the bi-modal design story (nose-prop placement, the decoupled core).
- **R_g/c̄ window.** R_g/c̄ is reported, not used as a gate (the run flags values above 4), because
  the threshold citation (J. Exp. Biol. 212:2705) is still open. R/c̄ is listed alongside it for
  continuity with `samara_optimize`.
- **Strip-theory slenderness.** Designs whose root chord over hub radius is more than 1.5× the
  baseline's 1.78 get a flag: very wide chords (×1.6 and up) and an 8 % hub cutout.
- **Mass model.** The payload keeps the baseline prop/core/structure ratios. Extra blades add
  wing mass but no extra hub structure, so coupled mode is, if anything, optimistic for
  multi-blade designs.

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
python samara_coning.py                       # fixed cone vs free hinge vs flexing blade (~1 min)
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
vibration (32 g → 0), shortens settling after the engine cut (3.0 → 2.0 s) and cuts the altitude
lost in that transition (8.3 → 3.7 m). With 3 or more blades the spin axis becomes the *maximum*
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
remaining multi-blade gains are dynamic: no 1/rev, about 1.4 s settling and about 3.6 m altitude
lost. Only span, or a lighter payload (20 g payload gives −15 % V_d), lowers descent in this mode.

**So whether a multi-blade or wide-chord morphology is worth it depends on wing areal
density σ.** With a solid PLA blade (σ ≈ 2.4 kg/m²) it is not, except for the
vibration and transition benefits. A lighter wing (a shell, or film on spars) moves
the result toward the fixed-mass column, where a 3-blade rotor gives −24 %. The next useful
measurement is σ for a real wing build.

For mission context, the swarm parameter study in the project files (`summary.txt`, outside the
repo) shows the share of fire edge seen rising from 5.3 % at a sink rate of 2.9 m/s to 13.4 % at
1.2 m/s. No morphology tested here gets below about 1.6 m/s, even at fixed mass.

## Tilt (coning) designs — fixed cone vs hinge vs flex (2026-12-14)

`samara_coning.py` (≈1 min) compares how the wing gets its upward tilt β. For the stability
numbers the sweep uses the coned-wing mass model from PR #29, so every design is judged by the
pendulum margin: the height of the thrust centre minus the height of the CG.

- **Fixed cone.** β is printed into the part (10°). 04_cad now writes this variant as
  `sycamore_cone10_{blade,root}.stl`. The mesh's CG height (2.62 cm) matches the coned mass
  model (2.65 cm).
- **Free hinge.** A flat blade on a hub flap hinge. β is found where the lift moment balances
  the centrifugal and gravity moments.
- **Flex.** A solid printed blade that bends instead of hinging. It is modelled as an
  equivalent root spring k = 2EI/L ≈ 1.2 N·m/rad (PLA, 04_cad section).

| baseline wing, 75 g | β in flight | V_d [m/s] | pendulum margin | settle / alt lost |
|---|---|---|---|---|
| flat (reference) | 0° | 2.86 | +0.70 cm | 3.0 s / 8.0 m |
| fixed 10° cone | 10° | 2.90 | **+2.63 cm** | 3.1 s / 8.3 m |
| free hinge | 1.1° | 2.86 | +0.91 cm | 2.9 s / 7.9 m |
| flex (solid PLA) | 0.8° | 2.86 | +0.86 cm | 2.9 s / 7.9 m |

- **A hinge or a flexing blade barely cones at all (about 1°), not 10°.** At 650 RPM the
  centrifugal stiffness, Ω²·∫r²dm ≈ 3 N·m/rad, is far larger than the net lift moment, and the
  PLA blade's own bending stiffness adds about a third more. In practice the hinge and flex
  designs behave like a flat wing.
- **Descent and transition hardly change** between the designs: V_d moves by 1.4% and
  settling by ≤0.2 s.
- **The fixed cone roughly triples the pendulum margin**, from 0.9 to 2.6 cm, because it raises
  the thrust centre much more than it raises the CG. It is the most stable option.
- **All designs remain pendulum-stable** for 20 g to 80 g payloads, and also with 3 blades.
  The hinge and flex cones adapt only from 0.6° to 1.3° across that mass range.
- **Suggestion: print the cone in.** It is the simplest build and has the largest stability
  margin. A hinge adds hardware without adding meaningful coning at this spin rate.

Full tables: `output/morphology/coning.{md,csv,png}`.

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
- **Coning model.** This is a quasi-static flap balance with the hinge on the spin axis. It has
  no flap dynamics or lead-lag. The aero assumes the craft spins about the hub, but a single
  wing really spins about its CG (6.7 cm outboard), which would weaken the centrifugal term for
  inboard stations, so the hinge β is a lower estimate. The flex spring is an order-of-magnitude
  stand-in for a distributed beam, and printed-PLA stiffness depends on layer direction.
- **Mass model.** The payload keeps the baseline prop/core/structure ratios. Extra blades add
  wing mass but no extra hub structure, so coupled mode is, if anything, optimistic for
  multi-blade designs.

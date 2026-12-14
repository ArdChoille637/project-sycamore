# Cicada × samara hybrid prototypes (full size)

The drop-test kit in `04_cad/print/` flies thin flat plates (0.8–1.6 mm). They are good
for checking the BEM but have no room inside for anything. These three prototypes trade
that for volume. Each one has:

* **thick hollow wings**: a cambered section, 16 % thick at the root and 12 % at the
  tip, with 0.84 mm skins, a web at the quarter chord and a 6 mm spar. Each wing has
  about 105 cm³ inside, in two bays. The front bay is open at the root, so ballast or a
  battery cell can go in before the fitting is glued on. The aft bay is sealed.
* **a cicada-style body** with a 67–85 cm³ electronics bay, a nose-motor pad on top
  (12 × 12 mm and 16 mm M2 patterns) and a deep keel below, so the battery hangs under
  the rotor.
* **a printed mechanism** that switches the airframe between autorotation and a
  second flight mode.

Every number below comes from `hybrid_kit.py`, and its generated report is
[`HYBRID_KIT.md`](HYBRID_KIT.md). That report has the full tables: parts, masses,
every detent with cd0 0.025 and 0.040, payload capacity, and the mass-vs-volume trade.

![tymbal](render_tymbal.png)
![tegmen](render_tegmen.png)
![nymph](render_nymph.png)
![wing section](render_wing_section.png)

## The three concepts

| | **Nymph** | **Tymbal** | **Tegmen** |
|---|---|---|---|
| wings | 1 (monocopter samara) | 2 | 4 |
| body | seed pod, 88 × 44 mm | cicada body, 116 × 68 mm (with clevis bosses) | round thorax, 89 × 89 mm |
| mechanism | **pitch switch**: the wing turns on an M6 axle, and an M3 lock screw sets the detent | **cone hinge**: each wing swings up about a chordwise M3 pivot in a body clevis, and an M3 lock screw sets the detent | same cone hinge as Tymbal |
| detents | spin −2.6°, fast −8°, feather +12° | spin β 10°, steep 35°, stow 90° | spin 10°, steep 35°, stow 90° |
| R | 307 mm | 294 mm | 304 mm |
| mass (PLA, as built) | 134 g | 195 g | 317 g |
| V_d in spin mode | 3.6 m/s (3.9 at cd0 0.04) | 3.8 (4.0) | 3.8 (4.2) |
| pendulum margin | +17 mm | +16 mm | +13 mm |

What each mode is for:

* **Nymph, feather (+12°).** The BEM finds no autorotation for this wing from 0° pitch
  upward, so at +12° the wing stops driving the spin. That is the powered mode: the nose
  prop flies the craft without fighting the rotor. Without the prop it falls fast,
  about 10 m/s on the ballistic estimate. **Fast (−8°)** still autorotates, but sinks
  at 5.2 m/s and spins at 1120 RPM: a dash-down mode.
* **Tymbal and Tegmen, stow (90°).** The wings fold straight up over the back. The craft
  becomes a compact dart for powered flight, launch from a tube, or a fast drop (no
  spin, about 23–27 m/s ballistic). **Steep (35°)** gives a smaller disk and a faster
  spinning descent (4.2–4.4 m/s) with a much larger pendulum margin, which makes it a
  steadier dash-down mode. Coning the wing from 5° to 60° moves V_d smoothly from 3.7 to
  5.7 m/s, so a servo on this hinge could later make descent rate a control input.
* All four Tegmen wings fold to 90° without touching (checked on the meshes). The check
  runs at every detent, for every concept.

## Mass vs volume: the trade you asked about

Volume itself costs almost nothing. What costs mass is skin area, and a thick wing has
about twice the wetted area of a flat plate. As built (PLA, 2 perimeters) one wing panel
weighs 42.6 g, against 23 g for the kit's thin solid plate scaled to full size. That
puts all three craft 0.3–0.5 m/s above the thin-plate reference (3.3–3.4 m/s at the same
body and electronics). Two cheap changes recover it:

| wing option | panel | Tymbal V_d | Tegmen V_d | Nymph V_d |
|---|---|---|---|---|
| PLA, 2 perimeters (as built) | 42.6 g | 3.76 | 3.83 | 3.57 |
| thin solid plate, no volume (reference) | 23.3 g | 3.36 | 3.33 | 3.31 |
| PLA, 1 perimeter (0.42 mm skins) | 21 g | 3.32 | 3.28 | 3.28 |
| LW-PLA foamed, 2 perimeters | 24 g | 3.20 | 3.22 | 3.16 |
| LW-PLA foamed, 1 perimeter | 12 g | **2.92** | **2.86** | **2.97** |

So the thick wing with LW-PLA skins descends slower than the thin solid plate, and it
has 105 cm³ inside each wing. Payload is cheap at these masses: 50 g of extra payload
adds only 0.3–0.6 m/s (Payload capacity table in `HYBRID_KIT.md`). Tegmen gains least
per gram, because its four wings already dominate its mass.

## Flight checks (01_aero models)

* **BEM equilibrium.** The planform is run through `samara_bem.solve` with the cone,
  pitch and blade count of each detent. dQ/dΩ < 0 in every spinning detent, so the
  RPM corrects itself.
* **Pendulum (CG vs thrust centre).** This uses the coned-wing criterion from
  `samara_mass`, with the cone apex at the actual hinge. The CG and inertia come from
  the meshes: each part at its estimated mass, the motor and prop (15 g) on the top pad,
  and the core (22.5 g) on the bay floor. Every spinning detent is stable. Folding to
  35° raises the thrust centre faster than the CG, so the margin grows.
* **Wing chordwise CG.** It sits at 47 % of the chord, which is aft of a seed-style
  samara (that keeps its mass at the leading edge). The fittings hold the pitch rigidly,
  so this is a torsion load on the root, not a free pitch instability. Putting the
  battery cell or ballast in the front bay moves it forward.
* **Hover-cut transition** (`samara_transient`): the craft settles into autorotation in
  about 3–4 s and loses 10–13 m doing it. That is the minimum height at which to cut
  the motor.
* **Thick-section drag.** The LEV section model is a thin-plate model. Raising cd0 from
  0.025 to 0.040 adds 0.2–0.4 m/s and drops the RPM by about 20 %. Treat the V_d
  numbers as ±0.3 m/s until a drop measures them.

## Printing (Bambu Lab A1, PLA or LW-PLA, 0.4 mm nozzle)

| part | orientation | settings |
|---|---|---|
| `wing_panel.stl` (all concepts share it) | standing on its root face, 240 mm tall | 2 walls (0.84 mm), **0 % sparse infill** (the bays are modelled), 4 top/bottom layers, 0.2 mm layers, 5 mm brim, outer wall first |
| `*_body_top.stl` / `*_body_bottom.stl` | flat deck on the plate (the halves come out of the generator already oriented) | 2 walls, 15 % gyroid. The sides are chamfered at 45°, so no supports are needed. |
| `*_fitting.stl` | rib face down | 3 walls, 25 % gyroid; tongue or flange printed upright |

Every STL is already in its print orientation. The generator checks each part for
downward faces flatter than 40° off the bed. What remains (under 150 mm² per part) is
bridging over holes and the wing's tip cap, so nothing needs supports.

Ready plates are in `3mf/`: `<concept>_body_fittings.3mf` and `<concept>_wings.3mf`
(up to four panels standing). For LW-PLA, foam at about 230–250 °C and print with
1 wall to get the lightest row in the table.

**Hardware.** For each wing: a 6 mm spar about 163 mm long (hardwood dowel or a 6 × 4
carbon tube), glued through the fitting rib into the panel, plus a Ø3 × 14 mm pin in the
aft hole so the joint cannot twist. The rib closes the front bay, so load the bay
before gluing; the rib has a wire hole into it. Tymbal and Tegmen use an
M3 × 20 pivot and an M3 × 20 lock screw with nyloc nuts per wing. Nymph uses an M6 × 25
axle screw: it goes from inside the pod through the boss and self-taps into the 5 mm
pilot in the flange. It also needs one M3 lock screw. Every body uses M3 through-bolts
in the columns to clamp its two halves.

**Changing modes.** Remove the lock screw, swing or turn the wing to the next hole,
and refit the screw. Nymph's flange has one lock hole per detent, 120° apart, so
detents a few degrees apart never share a hole.

## Drop tests

Use the same protocol as the half-scale kit:
[`../print/DROP_TEST.md`](../print/DROP_TEST.md), with its log template.
`drop_analysis.py` now accepts the full-size prototypes:

* `design`: `nymph`, `tymbal` or `tegmen`, optionally with a detent (`tymbal:steep`,
  `nymph:fast`; default `spin`). Only the spinning detents can be
  analysed: `nymph:feather` and `:stow` do not autorotate, and the script skips them
  with a message.
* `scale`: 1.
* `blade_g`: one wing as flown (panel + spar + fitting + pin), or one value per wing
  separated by `;`.
* `hub_g`: both body halves.
* `ballast_g` / `total_g`: everything else (screws, electronics or a dummy battery,
  ballast).

The script rebuilds the meshes to get the inertia, re-solves the BEM at the weighed
mass and that day's air, and compares each marker crossing with the model's own release
trajectory.

At full size, spin-up from rest is slow. A 6 m drop from rest reaches only 13–22 % of
steady RPM by the floor (predicted fall time about 1.43–1.46 s), so a short drop mostly
measures spin-up. To check the steady V_d, use a palm-spun release (log `release_rpm`)
or a 10 m+ drop. The model predicts 2.1–2.2 s for 10 m from rest.

## Caveats

* Masses are slicer-free estimates (shell + infill from the mesh area and volume). Weigh
  the parts: they vary by about ±15 %.
* The BEM treats the thick cambered section with the thin-plate LEV model, bracketed by
  two drag levels. Camber is not modelled.
* Mono (Nymph): as in the rest of the project, the aero puts the spin axis at the hub,
  while the CG sits 69 mm outboard.
* Ballistic speeds for stow and feather are a C_D 1.0 plan-area estimate, not a model.
* Tegmen at 317 g is heavy as built. It is the concept that most needs LW-PLA.
